#!/usr/bin/env python3
"""Optional private evidence preflight. Never certifies the visuals or reviewer identity."""
import argparse
import hashlib
import json
import sys
from datetime import datetime
from fractions import Fraction
from pathlib import Path

import jsonschema

T1_COMMIT = "ece786593e9c23d2058b876886e3035637c97817"
T1_SHA = "67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19"


class Blocked(ValueError):
    pass


def require(ok, why):
    if not ok:
        raise Blocked(why)


def digest(value):
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()


def basis(record):
    return digest({k: v for k, v in record.items() if k != "review"})


def signed(record, label):
    review = record.get("review")
    require(review and review["decision"] == "PASS" and review["role"] == "root",
            f"{label}: root PASS review missing")
    require(review["basis_sha256"] == basis(record), f"{label}: reviewed record changed")
    stamp = datetime.fromisoformat(review["utc"].replace("Z", "+00:00"))
    require(stamp.tzinfo is not None and stamp.utcoffset().total_seconds() == 0,
            f"{label}: use UTC review time")
    return stamp


def by_id(rows, label):
    result = {row["id"]: row for row in rows}
    require(len(rows) == len(result), f"duplicate {label} ID")
    return result


class Gate:
    def __init__(self, ledger, root):
        self.l = ledger
        self.root = root.resolve()
        self.cache = {}
        self.frames = []
        self.pair_rows = {}
        self.source_hash = ""
        self.timebase = None
        self.cast = by_id(ledger["cast_variants"], "cast")
        self.moves = by_id(ledger["motion_library"], "motion")
        self.assets = by_id(ledger["assets"], "asset")
        shot_ids = by_id(ledger["shots"], "shot")
        by_id(ledger["issues"], "issue")
        require(all(i["shot_id"] in shot_ids for i in ledger["issues"]), "error refers to unknown shot")

    def file(self, record):
        path = (self.root / record["path"]).resolve()
        require(path.is_relative_to(self.root) and not Path(record["path"]).is_absolute(),
                "evidence must live below the private ledger directory")
        require(path.is_file(), f"missing evidence: {record['path']}")
        if path not in self.cache:
            with path.open("rb") as stream:
                self.cache[path] = hashlib.file_digest(stream, "sha256").hexdigest()
        require(self.cache[path] == record["sha256"], f"evidence hash changed: {record['path']}")
        return path

    def read(self, record):
        return json.loads(self.file(record).read_text(encoding="utf-8"))

    def evidence(self, data):
        if isinstance(data, dict):
            if set(data) == {"path", "sha256"}:
                self.file(data)
            else:
                for item in data.values():
                    self.evidence(item)
        elif isinstance(data, list):
            for item in data:
                self.evidence(item)

    def source(self):
        source = self.l["source"]
        base = self.l["base"]
        require(source and base and self.l["phase"] not in ("DRAFT", "BLOCKED"),
                "source/project base incomplete or phase blocked")
        self.evidence(source)
        self.source_hash = source["video"]["sha256"]
        pts = self.read(source["pts_manifest"])
        require(pts["source_sha256"] == self.source_hash, "PTS manifest source mismatch")
        timebase = Fraction(pts["time_base"])
        frames = pts["frames"]
        require(timebase > 0 and frames, "empty or invalid PTS manifest")
        start = frames[0]["pts"]
        for i, row in enumerate(frames):
            require(type(row["pts"]) is int and row["ordinal"] == i,
                    f"invalid decoded ordinal {i}")
            require(i == 0 or row["pts"] > frames[i-1]["pts"], f"PTS not increasing at {i}")
            require(Fraction(row["elapsed"]) == (row["pts"] - start) * timebase,
                    f"elapsed mismatch at {i}")
        self.frames = frames
        self.timebase = timebase
        require(Fraction(source["duration_seconds"]) >= Fraction(frames[-1]["elapsed"]) and
                Fraction(source["duration_seconds"]) > 0, "invalid source duration")
        require(base["base_preserved"], "baseline changed")
        if base["t1_used"]:
            require(base["t1_commit"] == T1_COMMIT and base["t1_sha256"] == T1_SHA,
                    "T1 is not the canonical original")
        last = -1
        for shot in self.l["shots"]:
            require(shot["first"] == last+1 <= shot["last"] < len(frames),
                    f"{shot['id']}: shot chronology gap/overlap")
            last = shot["last"]
        require(last == len(frames)-1, "shot plan must cover all source ordinals")

    def asset(self, a):
        self.evidence(a)
        if a["kind"] == "environment_large":
            require(a["origin"] == "authored", f"{a['id']}: self-build required")
        if a["kind"] == "basic_furniture":
            require(a["origin"] in ("authored", "existing_project"), f"{a['id']}: no generic online furniture")
        if a["kind"] == "base_t1":
            require(a["origin"] == "existing_t1" and self.l["base"]["t1_used"]
                    and a["download_or_model"]["sha256"] == T1_SHA,
                    f"{a['id']}: canonical T1 copy required")
        if a["kind"] == "special_small":
            require(a["search_attempts"], f"{a['id']}: search real online free model first")
        if a["origin"] == "online_free_licensed":
            require(a["kind"] == "special_small", f"{a['id']}: online only for special small assets")
            require(all(a[x] for x in ("source_url", "author", "license", "license_url", "license_proof")),
                    f"{a['id']}: actual model and license proof required")

    def shot(self, shot, version):
        proof = shot[version.lower()]
        label = f"{version}/{shot['id']}"
        require(proof and proof["status"] == "PASS" and all(proof["checks"].values()),
                f"{label}: visual checks not passed")
        # Signed root proof binds to exact plan + proof, not only rendered pixels.
        plan = {k: v for k, v in shot.items() if k not in ("v1", "v2")}
        signed_proof = {"plan": plan, **proof}
        stamp = signed(signed_proof, label)
        self.evidence(proof)
        for cid in shot["cast_variants"]:
            cast = self.cast[cid]
            self.evidence(cast)
            require(signed(cast, cid) <= stamp, f"{cid}: cast approval came after shot")
        for mid in shot["motion_ids"]:
            m = self.moves[mid]
            self.evidence(m)
            require(signed(m, mid) <= stamp, f"{mid}: motion approval came after shot")
            require(m["rig_fingerprint"] in {self.cast[x]["rig_fingerprint"] for x in shot["cast_variants"]},
                    f"{mid}: incompatible shot rig")
            require(Fraction(m["time_base"]) > 0 and Fraction(m["first_elapsed"]) <= Fraction(m["last_elapsed"])
                    and m["first"] <= m["last"] and all(m["first"] <= n <= m["last"] for n in m["beat_ordinals"]),
                    f"{mid}: invalid motion source window")
            if m["source_sha256"] == self.source_hash:
                require(m["last"] < len(self.frames) and
                        (m["first_pts"], m["last_pts"]) == (self.frames[m["first"]]["pts"], self.frames[m["last"]]["pts"]),
                        f"{mid}: source motion PTS mismatch")
                require(Fraction(m["time_base"]) == self.timebase
                        and Fraction(m["first_elapsed"]) == Fraction(self.frames[m["first"]]["elapsed"])
                        and Fraction(m["last_elapsed"]) == Fraction(self.frames[m["last"]]["elapsed"]),
                        f"{mid}: source motion timebase/elapsed mismatch")
        for aid in shot["asset_ids"]:
            self.asset(self.assets[aid])

        keys = {shot["first"], shot["last"]}
        comedy = shot["comedy"]
        for beat in shot["critical_beats"]:
            require(shot["first"] <= beat["before"] <= beat["beat"] <= beat["after"] <= shot["last"],
                    f"{label}: invalid critical beat")
            keys.update((beat["before"], beat["beat"], beat["after"]))
        for name in ("setup", "reaction", "hold", "payoff"):
            beat = comedy[name]
            if beat:
                require(shot["first"] <= beat["first"] <= beat["last"] <= shot["last"],
                        f"{label}: invalid {name} beat")
                keys.update((beat["first"], beat["last"]))
        require(keys <= set(proof["key_ordinals"]) <= set(range(shot["first"], shot["last"]+1)),
                f"{label}: missing or invalid key frame witness")

        pairs = self.read(proof["pairs"])
        require((pairs["source_sha256"], pairs["shot_id"], pairs["version"]) ==
                (self.source_hash, shot["id"], version), f"{label}: pair manifest identity mismatch")
        rows = pairs["rows"]
        require([r["ordinal"] for r in rows] == list(range(shot["first"], shot["last"]+1)),
                f"{label}: one exact pair per source frame required")
        for row in rows:
            frame = self.frames[row["ordinal"]]
            elapsed = Fraction(frame["elapsed"])
            require(row["source_pts"] == frame["pts"] and Fraction(row["source_elapsed"]) ==
                    Fraction(row["render_elapsed"]) == elapsed, f"{label}: mistimed pair {row['ordinal']}")
            self.file(row["source"])
            self.file(row["render"])
            require(row["source"]["sha256"] != row["render"]["sha256"],
                    f"{label}: source substituted for actual render")
            if version == "V2":
                original = self.pair_rows[("V1", shot["id"])][row["ordinal"]-shot["first"]]
                self.file(row["v1"])
                require(row["source"]["sha256"] == original["source"]["sha256"] and
                        row["v1"]["sha256"] == original["render"]["sha256"],
                        f"{label}: V1/source proof changed at {row['ordinal']}")
        self.pair_rows[(version, shot["id"])] = rows

        misc = self.read(proof["misc_switches"])
        require(misc["shot_id"] == shot["id"] and misc["version"] == version, f"{label}: Misc shot/version mismatch")
        actors = misc["actors"]
        require(sorted(a["cast_variant"] for a in actors) == sorted(shot["cast_variants"]),
                f"{label}: missing or duplicate Misc actor log")
        for actor in actors:
            require(actor["binding"] == {"channel": "misc_fx", "object": "Misc", "material": "MT_Misc"}
                    and actor["other_expression_layers"] is False,
                    f"{label}: non-native/parallel expression layer")
            switches = actor["switches"]
            ordinals = [r["ordinal"] for r in switches]
            require(ordinals and ordinals[0] == shot["first"] and ordinals == sorted(set(ordinals))
                    and ordinals[-1] <= shot["last"], f"{label}: bad stepped Misc timing")
            require(all(type(r["texture_id"]) is int and r["texture_id"] >= 0 for r in switches),
                    f"{label}: invalid Misc ID")
        if version == "V2":
            require(proof["version_ids"] == shot["v1"]["version_ids"], f"{label}: V1 version IDs changed")
            old = self.read(shot["v1"]["misc_switches"])
            require(misc["actors"] == old["actors"], f"{label}: V1 Misc timing or IDs changed")
        for issue in self.l["issues"]:
            if issue["shot_id"] == shot["id"] and issue["version"] == version:
                self.issue(issue, stamp)
        return stamp

    def issue(self, issue, shot_timestamp):
        label = issue["id"]
        require(issue["status"] == "FIXED" and issue["after"], f"{label}: open error")
        self.evidence(issue)
        before, after = issue["before"], issue["after"]
        require(before["ordinal"] == after["ordinal"] and 0 <= before["ordinal"] < len(self.frames),
                f"{label}: before/after ordinal mismatch")
        frame = self.frames[before["ordinal"]]
        require(before["source_pts"] == after["source_pts"] == frame["pts"]
                and Fraction(before["elapsed"]) == Fraction(after["elapsed"]) == Fraction(frame["elapsed"])
                and before["source"]["sha256"] == after["source"]["sha256"],
                f"{label}: before/after not same original instant")
        require(before["render"]["sha256"] != after["render"]["sha256"], f"{label}: no new repair evidence")
        require(not issue["regression"] or issue["rollback_checkpoint"], f"{label}: rollback evidence required")
        require(signed(issue, label) <= shot_timestamp, f"{label}: shot approval older than fix")

    def cut(self, left, right, version):
        cuts = [c for c in self.l["cuts"] if (c["left_shot"], c["right_shot"], c["version"]) ==
                (left["id"], right["id"], version)]
        label = f"{version} cut {left['id']} → {right['id']}"
        require(len(cuts) == 1, f"{label}: one cut sheet required")
        cut = cuts[0]
        a, b = cut["before"], cut["after"]
        ln, rn = left["last"]-left["first"]+1, right["last"]-right["first"]+1
        require(min(3, ln) <= len(a) <= min(5, ln) and min(3, rn) <= len(b) <= min(5, rn)
                and a == list(range(left["last"]-len(a)+1, left["last"]+1))
                and b == list(range(right["first"], right["first"]+len(b))),
                f"{label}: actual 3–5 frames on each cut side required")
        require(ln >= 3 and rn >= 3 or cut["short_edge_reason"].strip(), f"{label}: short edge reason required")
        require(all(cut["checks"].values()), f"{label}: continuity check failed")
        self.evidence(cut)
        return signed(cut, label)

    def shots(self, version, through=None):
        previous, stamp, latest = None, None, None
        found = False
        for shot in self.l["shots"]:
            new = self.shot(shot, version)
            require(stamp is None or new >= stamp, f"{shot['id']}: shot approvals not in chronological order")
            if previous:
                cut_stamp = self.cut(previous, shot, version)
                require(cut_stamp >= new, f"{shot['id']}: cut review predates right shot")
                latest = max(latest, cut_stamp, new)
            else:
                latest = new
            previous, stamp = shot, new
            if shot["id"] == through:
                found = True
                break
        require(through is None or found, "unknown target shot")
        return latest

    def lock(self, version, last_stamp):
        release = self.l["v1_lock"] if version == "V1" else self.l["v2_release"]["delivery"]
        require(release, f"{version}: release/lock missing")
        self.evidence(release)
        review_record = release if version == "V1" else {"polish_changes": self.l["v2_release"]["polish_changes"], **release}
        require(signed(review_record, version+" delivery") >= last_stamp, f"{version}: delivery review stale")
        invariants = self.read(release["invariants"])
        required = {"timeline_pts", "camera", "cast_appearance", "native_rigs", "misc_timing",
                    "pose_and_actions", "prop_and_layout", "continuity", "cause_state", "interpolation"}
        require(required <= set(invariants), f"{version}: incomplete invariant manifest")
        state = self.read(release["causal_state_ledger"])
        require(state["source_sha256"] == self.source_hash, f"{version}: causal state source mismatch")
        events = by_id(state["events"], "causal event")
        required_fields = ("held_by_before", "held_by_after", "hand_before", "hand_after",
                           "prop_state_before", "prop_state_after", "misc_before", "misc_after", "event_and_response")
        for e in events.values():
            require(0 <= e["cause_ordinal"] <= e["effect_ordinal"] < len(self.frames),
                    f"{e['id']}: invalid cause → response chronology")
            require(all(k in e and e[k] is not None for k in required_fields),
                    f"{e['id']}: incomplete causal/prop/Misc state")
        if version == "V2":
            prior = self.read(self.l["v1_lock"]["causal_state_ledger"])
            require(state == prior, "V2 changed causal state ledger")
            require(release["invariants"]["sha256"] == self.l["v1_lock"]["invariants"]["sha256"],
                    "V2 changed locked content/timing")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ledger", type=Path)
    p.add_argument("--mode", choices=("draft", "shot", "v1", "v2"), default="draft")
    p.add_argument("--shot")
    p.add_argument("--version", choices=("V1","V2"), default="V1")
    args = p.parse_args()
    ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    schema = json.loads(Path(__file__).with_name("ledger.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(ledger)
    gate = Gate(ledger, args.ledger.parent)
    if args.mode == "draft":
        print("DRAFT schema valid; no visual or delivery approval")
        return
    gate.source()
    if args.mode == "shot":
        require(args.shot, "provide --shot ID")
        if args.version == "V2":
            gate.lock("V1", gate.shots("V1"))
        gate.shots(args.version, args.shot)
    else:
        require(ledger["phase"] in ("V1_LOCKED","V2","COMPLETE"), "V1 not locked")
        gate.lock("V1", gate.shots("V1"))
        if args.mode == "v2":
            require(ledger["phase"] == "COMPLETE" and ledger["v2_release"], "V2 not ready for delivery")
            gate.lock("V2", gate.shots("V2"))
    print("METADATA AND SIGNED EVIDENCE CHECKS PASS; real visual/motion review and native gates still required")


if __name__ == "__main__":
    try:
        main()
    except (Blocked, ValueError, KeyError, TypeError, OSError, ArithmeticError, jsonschema.ValidationError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        sys.exit(2)
