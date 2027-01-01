#!/usr/bin/env python3
"""Optional private render worker. Byte/decoder checks only, NOT source/scene QA."""

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import shutil
import subprocess
import sys
import time
import uuid

from PIL import Image

SCHEMA = "jax-chunks/1"
PIN_ROLES = ("native", "renderer", "driver", "authorization", "source_timing")
SHA = re.compile(r"[0-9a-f]{64}\Z")
SETTINGS = {
    "scene", "engine", "width", "height", "samples", "threads", "fps_num",
    "fps_den", "first_native_frame", "first_source_ordinal", "frame_count", "runtime_tag",
}


class Blocked(RuntimeError):
    pass


def require(test, message):
    if not test:
        raise Blocked(message)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def hash_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_json(p):
    return json.loads(p.read_text(encoding="utf-8"))


def json_new(p, obj):
    """Create only; an existing receipt must never be replaced."""
    q = p.with_name(p.name + "." + uuid.uuid4().hex + ".pending")
    with q.open("xb") as f:
        f.write(canonical(obj) + b"\n")
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(q, p)
    finally:
        q.unlink()


def validate_pin(row, base):
    require(isinstance(row, dict) and set(row) == {"path", "sha256"}, "bad input pin")
    require(isinstance(row["sha256"], str) and SHA.fullmatch(row["sha256"]), "bad SHA256 pin")
    require(isinstance(row["path"], str) and row["path"], "missing input path")
    p = (base / row["path"]).resolve()
    require(p.is_file(), "pinned input unavailable")
    return p, row["sha256"]


def config(p):
    c = read_json(p)
    require(isinstance(c, dict) and set(c) == ({"schema", "extra_inputs", "settings"} | set(PIN_ROLES))
            and c["schema"] == SCHEMA, "unexpected config/schema")
    settings = c["settings"]
    require(isinstance(settings, dict) and set(settings) == SETTINGS, "unexpected render settings")
    def integer(key, low, high):
        require(type(settings[key]) is int and low <= settings[key] <= high, "bad " + key)
    for key in ("scene", "runtime_tag"):
        require(isinstance(settings[key], str) and 0 < len(settings[key]) <= 200, "bad " + key)
    require(settings["engine"] in ("BLENDER_EEVEE_NEXT", "CYCLES"), "unreviewed engine")
    for k in ("width", "height"): integer(k, 1, 8192)
    integer("samples", 1, 4096)
    integer("threads", 1, 2)
    integer("fps_num", 1, 32767)
    integer("fps_den", 1, 1001)
    integer("first_native_frame", -10000, 1000000)
    integer("first_source_ordinal", 0, 1000000)
    integer("frame_count", 1, 100000)
    pins = {role: validate_pin(c[role], p.parent) for role in PIN_ROLES}
    require(isinstance(c["extra_inputs"], dict), "extra_inputs must map logical label to pin")
    for name, row in c["extra_inputs"].items():
        require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", name)
                and name not in pins and name != "runner", "bad/duplicate extra pin")
        pins[name] = validate_pin(row, p.parent)
    pins["runner"] = (Path(__file__).resolve(), hash_file(Path(__file__).resolve()))
    identity = {
        "schema": SCHEMA, "settings": settings,
        "pins": {key: val[1] for key, val in pins.items()},
        "pillow_version": Image.__version__, "python_version": list(sys.version_info[:3]),
    }
    jobid = hashlib.sha256(canonical(identity)).hexdigest()
    return settings, pins, identity, jobid


def check_pins(pins):
    for name, (p, expected) in pins.items():
        require(p.is_file() and hash_file(p) == expected, "input SHA changed: " + name)


def wanted(settings):
    a = settings["first_source_ordinal"]
    return range(a, a + settings["frame_count"])


def frame_name(i):
    return f"frame-{i:07d}.png"


def frame_receipt(i):
    return f"frame-{i:07d}.json"


def image_meta(p, settings):
    require(p.is_file() and not p.is_symlink(), "missing non-symlink PNG")
    with Image.open(p) as im:
        require(im.format == "PNG" and im.mode == "RGB" and
                im.size == (settings["width"], settings["height"]) and
                getattr(im, "n_frames", 1) == 1, "invalid PNG mode/dimensions")
        im.verify()
    with Image.open(p) as im:
        im.load()
        pixels = hashlib.sha256(im.tobytes()).hexdigest()
    return {"bytes": p.stat().st_size, "png_sha256": hash_file(p), "rgb_sha256": pixels}


def identity_receipt(job, identity, jobid, create=False):
    rec = job / "RUN.json"
    target = {"job_id": jobid, "identity": identity}
    if create and not job.exists():
        job.mkdir(parents=True)
        (job / "frames").mkdir()
        (job / "receipts").mkdir()
        (job / "attempts").mkdir()
        json_new(rec, target)
    if job.exists():
        require(not job.is_symlink() and rec.is_file() and not rec.is_symlink()
                and read_json(rec) == target, "run identity missing/mismatched; preserve existing work")
        for name in ("frames", "receipts", "attempts"):
            require((job / name).is_dir() and not (job / name).is_symlink(), "run directory not genuine")


def current(job, settings, jobid):
    good = []
    if not job.exists():
        return good
    expected_images = {frame_name(i) for i in wanted(settings)}
    expected_receipts = {frame_receipt(i) for i in wanted(settings)}
    require({p.name for p in (job / "frames").iterdir()} <= expected_images
            and {p.name for p in (job / "receipts").iterdir()} <= expected_receipts,
            "unexpected/stale object in current frames or receipts")
    for i in wanted(settings):
        f = job / "frames" / frame_name(i)
        r = job / "receipts" / frame_receipt(i)
        if not f.exists() and not r.exists():
            continue
        require(f.is_file() and r.is_file() and not r.is_symlink(),
                "orphan current image/receipt; preserve and inspect before retry")
        meta = read_json(r)
        expected = {
            "job_id": jobid, "ordinal": i, "native_frame": native_frame(settings, i),
            **image_meta(f, settings),
        }
        require(meta == expected, "receipt/image mismatch at ordinal " + str(i))
        good.append(i)
    return good


def native_frame(s, i):
    return s["first_native_frame"] + i - s["first_source_ordinal"]


@contextlib.contextmanager
def claim(path, wait):
    require(path.parent.is_dir(), "lock parent not found; configure common lock")
    require(not path.is_symlink(), "symlink lock is not safe")
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        deadline = time.monotonic() + wait
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                require(time.monotonic() < deadline, "lock wait expired; no render started")
                time.sleep(min(0.5, max(0.01, deadline - time.monotonic())))
        yield
    finally:
        os.close(fd)


def run_chunk(job, settings, pins, jobid, batch, common_lock, wait, timeout):
    require(1 <= len(batch) <= 16 and set(batch) <= set(wanted(settings)), "chunk scope invalid")
    attempt = job / "attempts" / (time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + uuid.uuid4().hex)
    attempt.mkdir()
    output = attempt / "output"
    output.mkdir()
    request = {
        "schema": SCHEMA, "job_id": jobid, "settings": settings,
        "frames": [{"ordinal": i, "native_frame": native_frame(settings, i)} for i in batch],
        "output": str(output.resolve()),
    }
    req = attempt / "REQUEST.json"
    json_new(req, request)
    command = [
        str(pins["renderer"][0]), "--disable-autoexec", "-b", str(pins["native"][0]),
        "-t", str(settings["threads"]), "--python-exit-code", "89",
        "--python", str(pins["driver"][0]), "--", str(req.resolve()),
    ]
    queued = time.monotonic()
    with claim(common_lock, wait):
        queue_wait = time.monotonic() - queued
        check_pins(pins)
        start = time.monotonic()
        with (attempt / "render.log").open("xb") as log:
            child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            try:
                status = child.wait(timeout=timeout or None)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
                status = child.returncode
        elapsed = time.monotonic() - start
        # Changed inputs invalidate ALL outputs from this attempt, even valid-looking PNGs.
        check_pins(pins)
    require({p.name for p in output.iterdir()} <= {frame_name(i) for i in batch},
            "attempt contains unexpected output; preserve for inspection")
    committed, faults = [], []
    for i in batch:
        f = output / frame_name(i)
        try:
            meta = image_meta(f, settings)
        except (Blocked, OSError, ValueError) as exc:
            faults.append({"ordinal": i, "reason": type(exc).__name__})
            continue
        receipt = {
            "job_id": jobid, "ordinal": i, "native_frame": native_frame(settings, i), **meta,
        }
        # A process exit may be nonzero after completed frames. Only actually decoded valid
        # output under this fresh exact request/pins is committed. No arbitrary old output.
        dst = job / "frames" / f.name
        dst_receipt = job / "receipts" / frame_receipt(i)
        require(not dst.exists() and not dst_receipt.exists(), "refuse to overwrite current frame")
        # Snapshot into a separate inode, so a later attempt-file edit cannot
        # mutate the committed current frame. Never replace an existing current file.
        pending = dst.with_name(dst.name + "." + uuid.uuid4().hex + ".pending")
        try:
            with f.open("rb") as src, pending.open("xb") as sink:
                shutil.copyfileobj(src, sink)
                sink.flush()
                os.fsync(sink.fileno())
            require(image_meta(pending, settings) == meta, "copied frame bytes changed")
            os.link(pending, dst)
        finally:
            if pending.exists():
                pending.unlink()
        json_new(dst_receipt, receipt)
        committed.append(receipt)
    report = {
        "job_id": jobid, "requested": batch, "process_returncode": status,
        "queue_wait_seconds": round(queue_wait, 3),
        "elapsed_seconds": round(elapsed, 3),
        "actual_new_frames": len(committed),
        "mean_seconds_per_new_frame": round(elapsed / len(committed), 3) if committed else None,
        "records": committed, "missing_or_invalid": faults,
        "note": "Local checkpoint only; prior authorized scene scope/source timing, source/visual approval and external durable backup separate.",
    }
    json_new(attempt / "CHUNK.json", report)
    print(json.dumps(report), flush=True)
    return status == 0 and not faults


def state(config_path, out):
    s, pins, identity, jid = config(config_path)
    check_pins(pins)
    job = out / jid
    identity_receipt(job, identity, jid)
    good = current(job, s, jid)
    return s, pins, identity, jid, job, good


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "run"])
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--lock", type=Path, help="same external Blender lock for all producers")
    parser.add_argument("--chunk-size", type=int, default=12)
    parser.add_argument("--max-chunks", type=int, default=1)
    parser.add_argument("--lock-wait", type=int, default=1800)
    parser.add_argument("--timeout", type=int, default=900, help="positive per-process timeout in seconds; adjust after measurement")
    a = parser.parse_args()
    try:
        require(1 <= a.chunk_size <= 16 and 1 <= a.max_chunks <= 100 and
                a.timeout > 0 and a.lock_wait >= 0, "invalid bounded execution option")
        s, pins, identity, jid, job, good = state(a.config.resolve(), a.out.resolve())
        miss = sorted(set(wanted(s)) - set(good))
        print(json.dumps({"job_id": jid, "verified": len(good), "total": s["frame_count"],
                          "remaining": len(miss), "next_ordinals": miss[:a.chunk_size]}), flush=True)
        if a.command == "plan" or not miss:
            return 0
        require(a.lock is not None, "shared external lock required")
        require(not a.lock.is_symlink(), "shared lock is symlink")
        a.out.mkdir(parents=True, exist_ok=True)
        # Per-run lock serializes competing resumes, distinct from expensive shared Blender lock.
        run_lock = a.out.resolve() / (jid + ".lock")
        require(a.lock.resolve() != run_lock, "do not nest the same lock")
        with claim(run_lock, 0):
            identity_receipt(job, identity, jid, create=True)
            good = current(job, s, jid)
            miss = sorted(set(wanted(s)) - set(good))
            for _ in range(a.max_chunks):
                if not miss:
                    break
                batch = miss[:a.chunk_size]
                if not run_chunk(job, s, pins, jid, batch, a.lock.resolve(), a.lock_wait, a.timeout):
                    return 2  # do not automatically retry nonzero render; verified partials retained
                good = current(job, s, jid)
                miss = sorted(set(wanted(s)) - set(good))
            print(json.dumps({"job_id": jid, "verified": len(good), "total": s["frame_count"],
                              "remaining": len(miss)}), flush=True)
        return 0
    except (Blocked, OSError, ValueError, KeyError, TypeError) as e:
        print("BLOCKED:", str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
