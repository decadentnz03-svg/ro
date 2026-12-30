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


def without_reviews(value):
    if isinstance(value, dict):
        return {k: without_reviews(v) for k, v in value.items() if k not in ("review", "qa5_review")}
    if isinstance(value, list):
        return [without_reviews(v) for v in value]
    return value


def basis(record):
    return digest(without_reviews(record))


def stamp_utc(value, label):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(stamp.tzinfo is not None and stamp.utcoffset().total_seconds() == 0,
            f"{label}: use UTC review/production time")
    return stamp


def assert_authority(authority):
    require(authority, "root must assign real producer, QA5 and root identities")
    identities = [authority.get(key) for key in ("producer", "qa5", "root")]
    require(all(isinstance(x, str) and x.strip() and x == x.strip() for x in identities)
            and len({x.casefold() for x in identities}) == 3,
            "producer, QA5 reviewer and root final approver must be distinct identities")


def signed(record, label, authority):
    """Dual PASS on one exact record. This does not authenticate actual people."""
    assert_authority(authority)
    require(record.get("produced_by") == authority["producer"], f"{label}: wrong producer identity")
    reviewed_hash = basis(record)
    times = []
    for field, role in (("qa5_review", "qa5"), ("review", "root")):
        review = record.get(field)
        require(review and review["decision"] == "PASS" and review["role"] == role
                and review["reviewer"] == authority[role],
                f"{label}: independent {role} PASS review missing, wrong identity or wrong role")
        require(review["basis_sha256"] == reviewed_hash, f"{label}: {role} reviewed record changed")
        times.append(stamp_utc(review["utc"], label))
    require(times[0] <= times[1], f"{label}: root approval predates QA5 retest")
    return tuple(times)


def shot_plan(shot):
    return {k: v for k, v in shot.items() if k not in ("v1", "v2", "v1_attempts", "v2_attempts")}


def preflight_record(ledger):
    return {
        "episode": ledger["episode"], "authority": ledger["authority"],
        "source": ledger["source"], "base": ledger["base"],
        "shot_plan": [shot_plan(shot) for shot in ledger["shots"]],
        "cast_variants": ledger["cast_variants"], "motion_library": ledger["motion_library"],
        "assets": ledger["assets"], **ledger["preflight"],
    }


def shot_record(ledger, shot, version):
    return {
        "episode": ledger["episode"], "authority": ledger["authority"],
        "preflight_basis_sha256": basis(preflight_record(ledger)),
        "version": version, "plan": shot_plan(shot),
        "attempt_history": shot[version.lower()+"_attempts"],
        "issues": [i for i in ledger["issues"] if i["shot_id"] == shot["id"] and i["version"] == version],
        **shot[version.lower()],
    }


def cut_record(ledger, cut):
    return {"episode": ledger["episode"], "authority": ledger["authority"],
            "preflight_basis_sha256": basis(preflight_record(ledger)), **cut}


def delivery_record(ledger, version):
    release = ledger["v1_lock"] if version == "V1" else ledger["v2_release"]["delivery"]
    record = {
        "episode": ledger["episode"], "authority": ledger["authority"], "version": version,
        "preflight_basis_sha256": basis(preflight_record(ledger)),
        "shot_bases": [basis(shot_record(ledger, s, version)) for s in ledger["shots"]],
        "cut_bases": [basis(cut_record(ledger, c)) for c in ledger["cuts"] if c["version"] == version],
        "issue_bases": [basis(i) for i in ledger["issues"] if i["version"] == version],
        **release,
    }
    if version == "V2":
        record["polish_changes"] = ledger["v2_release"]["polish_changes"]
        record["v1_delivery_basis_sha256"] = basis(delivery_record(ledger, "V1"))
    return record


def approval_snapshot(record, record_id):
    """Capture retained review fields under names not excluded from a new auth basis."""
    return {"record_id": record_id, "basis_sha256": basis(record),
            "qa5_pass": record["qa5_review"], "root_pass": record["review"]}


def snapshot_time(snapshot, expected_id, authority):
    require(snapshot and snapshot["record_id"] == expected_id, f"missing/wrong prerequisite {expected_id}")
    times = []
    for field, role in (("qa5_pass", "qa5"), ("root_pass", "root")):
        record = snapshot[field]
        require(record["decision"] == "PASS" and record["role"] == role
                and record["reviewer"] == authority[role]
                and record["basis_sha256"] == snapshot["basis_sha256"],
                f"{expected_id}: prerequisite historical pass identity/hash mismatch")
        times.append(stamp_utc(record["utc"], expected_id))
    require(times[0] <= times[1], f"{expected_id}: prerequisite root predates QA5")
    return times[1]


def attempt_receipt(attempt):
    """Archive this exact JSON object once; receipt path/hash itself is excluded."""
    return {k: v for k, v in attempt.items() if k != "receipt"}


def render_track_digest(manifest):
    """Content/timing identity independent of local evidence file paths."""
    rows = []
    for r in manifest["rows"]:
        rows.append({"ordinal": r["ordinal"],
                     "source_elapsed": str(Fraction(r["source_elapsed"])),
                     "render_elapsed": str(Fraction(r["render_elapsed"])),
                     "source_sha256": r["source"]["sha256"], "render_sha256": r["render"]["sha256"],
                     "v1_sha256": r["v1"]["sha256"] if "v1" in r else None})
    # If an authorized source remux changes container SHA/raw PTS but the decoded
    # pixels and elapsed clock remain identical, fresh spec review can retain frames.
    return digest({"shot_id": manifest["shot_id"], "version": manifest["version"], "rows": rows})


def validate_revalidated_track(attempt, pairs, label):
    if attempt["mode"] == "REVALIDATE_ONLY":
        require(render_track_digest(pairs) == attempt["retained_from"]["render_track_sha256"],
                f"{label}: revalidate-only changed source/timing/render frame bytes; rerender authorization needed")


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
        self.authority = ledger["authority"]
        self.authorized_after = {}
        self.cast = by_id(ledger["cast_variants"], "cast")
        self.moves = by_id(ledger["motion_library"], "motion")
        self.assets = by_id(ledger["assets"], "asset")
        shot_ids = by_id(ledger["shots"], "shot")
        by_id(ledger["issues"], "issue")
        require(all(i["shot_id"] in shot_ids for i in ledger["issues"]), "error refers to unknown shot")

    def signed(self, record, label):
        return signed(record, label, self.authority)

    def checks(self, checks, label, always_pass=()):
        for key, result in checks.items():
            state = result["status"]
            require(state in ("PASS", "N/A"), f"{label}/{key}: FAIL or BLOCKED")
            require(result["reason"].strip() and result["evidence"], f"{label}/{key}: no review evidence")
            if state == "N/A":
                require(key not in always_pass and result["na_kind"] in
                        ("occluded_in_source", "source_detail_unavailable", "not_applicable_shot"),
                        f"{label}/{key}: not a permissible evidenced N/A")
            else:
                require(result["na_kind"] is None, f"{label}/{key}: contradictory PASS/N/A")
            self.file(result["evidence"])

    def preflight(self):
        self.source()
        assert_authority(self.authority)
        pre = self.l["preflight"]
        require(pre and pre["status"] == "PASS", "preflight not independently passed")
        self.evidence(pre)
        self.checks(pre["checks"], "preflight",
                    always_pass=("source_bytes", "exact_pts", "story_intent", "complete_shot_plan", "map_base", "asset_rules"))
        qa, root = self.signed(preflight_record(self.l), "preflight")
        for shot in self.l["shots"]:
            for cid in shot["cast_variants"]:
                cast = self.cast[cid]
                self.evidence(cast)
                require(self.signed(cast, cid)[1] <= qa, f"{cid}: cast not approved before preflight")
            for mid in shot["motion_ids"]:
                motion = self.moves[mid]
                self.evidence(motion)
                require(self.signed(motion, mid)[1] <= qa, f"{mid}: motion not approved before preflight")
            for aid in shot["asset_ids"]:
                self.asset(self.assets[aid])
        self.authorized_after["V1"] = root
        return root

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
        data = self.file(record).read_bytes()
        require(hashlib.sha256(data).hexdigest() == record["sha256"],
                f"evidence bytes changed while reading: {record['path']}")
        return json.loads(data.decode("utf-8"))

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

    def prerequisite_ids(self, version, index):
        ep = self.l["episode"]
        return {"preflight": f"preflight:{ep}",
                "v1_delivery": f"delivery:{ep}:V1" if version == "V2" else None,
                "previous_shot": f"shot:{ep}:{version}:{self.l['shots'][index-1]['id']}" if index else None,
                "previous_inbound_cut": (f"cut:{ep}:{version}:{self.l['shots'][index-2]['id']}→{self.l['shots'][index-1]['id']}"
                                         if index >= 2 else None)}

    def prerequisite_time(self, prerequisites, version, index):
        keys = self.prerequisite_ids(version, index)
        require(set(prerequisites) == set(keys), "wrong prerequisite snapshot keys")
        times = []
        for key, record_id in keys.items():
            value = prerequisites[key]
            if record_id is None:
                require(value is None, f"unexpected prerequisite {key}")
            else:
                times.append(snapshot_time(value, record_id, self.authority))
        return max(times)

    def context(self, version, index):
        """Current prereqs, after actual prior gates have passed; not permission alone."""
        require(version in self.authorized_after, f"{version}: preflight/V1 lock not authorized")
        ids = self.prerequisite_ids(version, index)
        current = {"preflight": approval_snapshot(preflight_record(self.l), ids["preflight"]),
                   "v1_delivery": None, "previous_shot": None, "previous_inbound_cut": None}
        if version == "V2":
            current["v1_delivery"] = approval_snapshot(delivery_record(self.l, "V1"), ids["v1_delivery"])
        if index:
            previous = self.l["shots"][index-1]
            current["previous_shot"] = approval_snapshot(shot_record(self.l, previous, version), ids["previous_shot"])
        if index >= 2:
            cut = self.get_cut(self.l["shots"][index-2], self.l["shots"][index-1], version)
            current["previous_inbound_cut"] = approval_snapshot(cut_record(self.l, cut), ids["previous_inbound_cut"])
        return current

    def check_retained_render(self, retained, shot, version, qa_stamp, previous_started_receipts):
        archived = self.read(retained["approved_shot_record"])
        require(archived["episode"] == self.l["episode"] and archived["version"] == version
                and archived["plan"]["id"] == shot["id"] and archived["authority"] == self.authority
                and archived["status"] == "PASS", "retained render not an approved record for this shot")
        require(self.signed(archived, "retained prior shot")[1] <= qa_stamp,
                "retained record review postdates revalidation authorization")
        old_history = archived["attempt_history"]
        require(old_history and old_history[-1]["receipt"]
                and old_history[-1]["receipt"]["sha256"] in previous_started_receipts,
                "retained proof not from an earlier started receipt in this history")
        pairs = self.read(archived["pairs"])
        require(pairs["shot_id"] == shot["id"] and pairs["version"] == version
                and render_track_digest(pairs) == retained["render_track_sha256"],
                "retained track not the archived approved render frame bytes/timing")

    def attempts(self, shot, version, current, pending_allowed=False):
        """Validate append-only start receipts and the fresh latest authorization.

        This verifies structure and archived evidence, not authenticity of the reviewers or UTC clock.
        """
        label = f"{version}/{shot['id']}"
        history = shot[version.lower()+"_attempts"]
        require(history, f"{label}: missing current attempt authorization")
        index = next(i for i, s in enumerate(self.l["shots"]) if s["id"] == shot["id"])
        self.prerequisite_time(current, version, index)
        previous_receipt = None
        prior_end = None
        first_started = None
        last_started = None
        started_receipts = set()
        for number, attempt in enumerate(history, 1):
            auth = attempt["authorization"]
            require((auth["episode"], auth["shot_id"], auth["version"], auth["attempt_index"]) ==
                    (self.l["episode"], shot["id"], version, number), f"{label}: broken attempt identity/order")
            require(auth["prior_receipt_sha256"] == previous_receipt,
                    f"{label}: attempt history receipt chain changed or missing")
            self.evidence(auth)
            qa, root = self.signed(auth, f"{label}/attempt {number} authorization")
            prerequisite = self.prerequisite_time(auth["prerequisites"], version, index)
            require(qa >= prerequisite and (prior_end is None or qa >= prior_end),
                    f"{label}: backdated attempt authorization before prerequisite/previous receipt")
            if first_started is None:
                require(auth["mode"] == "BUILD", f"{label}: first actual start must be BUILD")
            else:
                require(auth["mode"] in ("RERENDER", "REVALIDATE_ONLY"), f"{label}: rework must append its actual scope")
            retained = auth["retained_from"]
            if auth["mode"] == "REVALIDATE_ONLY":
                require(retained, f"{label}: revalidate-only needs archived approved proof")
                self.check_retained_render(retained, shot, version, qa, started_receipts)
            else:
                require(retained is None, f"{label}: retained proof only for revalidate-only scope")
            start, void, reason, receipt = (attempt[k] for k in ("attempt_started_utc", "voided_utc", "void_reason", "receipt"))
            if start is None and void is None:
                require(pending_allowed and number == len(history) and receipt is None and reason is None,
                        f"{label}: unfinalized historical start receipt")
            else:
                require((start is None) != (void is None) and receipt,
                        f"{label}: require exactly one actual start or void receipt")
                require((reason is not None and bool(reason.strip())) if void else reason is None,
                        f"{label}: void reason must match unstarted cancellation")
                actual = stamp_utc(start if start else void, label)
                require(actual >= root and (prior_end is None or actual >= prior_end),
                        f"{label}: forged/backdated attempt time before signed authorization")
                require(self.read(receipt) == attempt_receipt(attempt),
                        f"{label}: immutable receipt and ledger entry differ")
                previous_receipt = receipt["sha256"]
                prior_end = actual
                if start:
                    if first_started is None:
                        first_started = start
                    last_started = actual
                    started_receipts.add(previous_receipt)
            if number == len(history):
                require(void is None, f"{label}: current attempt was voided, fresh authorization needed")
                require(auth["prerequisites"] == current,
                        f"{label}: stale current attempt authorization; append fresh one, preserve history")
        tail = history[-1]
        return {"first_started": first_started, "last_started": last_started if tail["attempt_started_utc"] else None,
                "mode": tail["authorization"]["mode"], "retained_from": tail["authorization"]["retained_from"]}

    def shot_timing(self, shot, version, current, qa_stamp):
        attempt = self.attempts(shot, version, current)
        proof = shot[version.lower()]
        require(proof["started_utc"] == attempt["first_started"],
                f"{version}/{shot['id']}: authentic first start was rewritten")
        require(attempt["last_started"] is not None and attempt["last_started"] <= qa_stamp,
                f"{version}/{shot['id']}: independent QA predates latest authorized attempt")
        return attempt

    def shot(self, shot, version, current):
        proof = shot[version.lower()]
        label = f"{version}/{shot['id']}"
        require(proof and proof["status"] == "PASS", f"{label}: visual checks not passed")
        self.checks(proof["checks"], label, always_pass=("render_integrity",))
        for issue in self.l["issues"]:
            if issue["shot_id"] == shot["id"] and issue["version"] == version:
                require(issue["status"] == "FIXED", f"{issue['id']}: open error (any severity)")
        qa_stamp, stamp = self.signed(shot_record(self.l, shot, version), label)
        attempt = self.shot_timing(shot, version, current, qa_stamp)
        started = attempt["last_started"]
        self.evidence(proof)
        for cid in shot["cast_variants"]:
            cast = self.cast[cid]
            self.evidence(cast)
            require(self.signed(cast, cid)[1] <= started, f"{cid}: cast approval came after shot start")
        for mid in shot["motion_ids"]:
            m = self.moves[mid]
            self.evidence(m)
            require(self.signed(m, mid)[1] <= started, f"{mid}: motion approval came after shot start")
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
        validate_revalidated_track(attempt, pairs, label)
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
                self.issue(issue, shot, version, qa_stamp)
        return stamp

    def issue(self, issue, shot, version, shot_qa_timestamp):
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
        witness_shot = shot
        ordinal = after["ordinal"]
        if issue["scope"] == "inbound_cut":
            index = next(i for i, s in enumerate(self.l["shots"]) if s["id"] == shot["id"])
            require(index > 0, f"{label}: first shot has no inbound cut")
            left = self.l["shots"][index-1]
            require(max(left["first"], left["last"]-4) <= ordinal <= min(shot["last"], shot["first"]+4),
                    f"{label}: inbound cut issue outside adjacent frame window")
            if ordinal < shot["first"]:
                witness_shot = left
        require(witness_shot["first"] <= ordinal <= witness_shot["last"],
                f"{label}: error evidence not from its shot or inbound cut")
        rendered = self.pair_rows[(version, witness_shot["id"])][ordinal-witness_shot["first"]]
        require(after["render"]["sha256"] == rendered["render"]["sha256"] and
                after["source"]["sha256"] == rendered["source"]["sha256"],
                f"{label}: retest not on current corrected rendered frame")
        require(self.signed(issue, label)[1] <= shot_qa_timestamp,
                f"{label}: shot QA5 approval is older than independent fix retest/root acceptance")

    def get_cut(self, left, right, version):
        cuts = [c for c in self.l["cuts"] if (c["left_shot"], c["right_shot"], c["version"]) ==
                (left["id"], right["id"], version)]
        label = f"{version} cut {left['id']} → {right['id']}"
        require(len(cuts) == 1, f"{label}: one cut sheet required")
        return cuts[0]

    def cut(self, left, right, version, left_released, right_released):
        label = f"{version} cut {left['id']} → {right['id']}"
        cut = self.get_cut(left, right, version)
        a, b = cut["before"], cut["after"]
        ln, rn = left["last"]-left["first"]+1, right["last"]-right["first"]+1
        require(min(3, ln) <= len(a) <= min(5, ln) and min(3, rn) <= len(b) <= min(5, rn)
                and a == list(range(left["last"]-len(a)+1, left["last"]+1))
                and b == list(range(right["first"], right["first"]+len(b))),
                f"{label}: actual 3–5 frames on each cut side required")
        require(ln >= 3 and rn >= 3 or cut["short_edge_reason"].strip(), f"{label}: short edge reason required")
        self.checks(cut["checks"], label, always_pass=("camera", "story_continuity"))
        require(cut["left_shot_basis_sha256"] == basis(shot_record(self.l, left, version)) and
                cut["right_shot_basis_sha256"] == basis(shot_record(self.l, right, version)),
                f"{label}: cut review does not bind current approved adjacent shot versions")
        self.evidence(cut)
        qa, root = self.signed(cut_record(self.l, cut), label)
        require(qa >= max(left_released, right_released), f"{label}: independent cut QA predates shot approvals")
        return root

    def shots(self, version, through=None):
        require(version in self.authorized_after, f"{version}: preflight/V1 lock not authorized")
        previous, previous_internal = None, None
        latest = self.authorized_after[version]
        found = False
        for index, shot in enumerate(self.l["shots"]):
            current = self.context(version, index)
            new = self.shot(shot, version, current)
            if previous:
                latest = self.cut(previous, shot, version, previous_internal, new)
            else:
                latest = new  # Shot 1 has no future-cut requirement.
            previous, previous_internal = shot, new
            if shot["id"] == through:
                found = True
                break
        require(through is None or found, "unknown target shot")
        return latest

    def prerequisites(self, version, shot_id):
        """Verify actual prior work and export the CURRENT prerequisites for QA5/root authorization."""
        require(version in self.authorized_after, f"{version}: preflight/V1 lock not authorized")
        index = next((i for i, s in enumerate(self.l["shots"]) if s["id"] == shot_id), None)
        require(index is not None, "unknown target shot")
        if index:
            # Complete the previous internal proof and its own inbound cut, not the future inbound cut.
            self.shots(version, self.l["shots"][index-1]["id"])
        return self.context(version, index)

    def start_shot(self, version, shot_id):
        """Verify the signed current authorization BEFORE actual build/revalidation."""
        current = self.prerequisites(version, shot_id)
        shot = next(s for s in self.l["shots"] if s["id"] == shot_id)
        return self.attempts(shot, version, current, pending_allowed=True)

    def lock(self, version, last_stamp):
        release = self.l["v1_lock"] if version == "V1" else self.l["v2_release"]["delivery"]
        require(release, f"{version}: release/lock missing")
        self.evidence(release)
        qa, root = self.signed(delivery_record(self.l, version), version+" delivery")
        require(qa >= last_stamp, f"{version}: independent full-episode review stale")
        expected_cuts = [(l["id"],r["id"]) for l,r in zip(self.l["shots"], self.l["shots"][1:])]
        actual_cuts = [(c["left_shot"],c["right_shot"]) for c in self.l["cuts"] if c["version"] == version]
        require(sorted(expected_cuts) == sorted(actual_cuts), f"{version}: unexpected/missing inbound cut sheet")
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
        else:
            self.authorized_after["V2"] = root
        return root


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ledger", type=Path)
    p.add_argument("--mode", choices=("draft", "preflight", "prerequisites", "start-shot", "shot", "v1", "v2"), default="draft")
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
    gate.preflight()
    if args.mode == "preflight":
        print("PREFLIGHT: QA5 and root record checks PASS; obtain shot 1 attempt authorization before building")
        return
    if args.mode in ("prerequisites", "start-shot", "shot"):
        require(args.shot, "provide --shot ID")
        if args.version == "V2":
            gate.lock("V1", gate.shots("V1"))
        if args.mode == "prerequisites":
            print(json.dumps(gate.prerequisites(args.version, args.shot), ensure_ascii=False, indent=2))
            return
        if args.mode == "start-shot":
            attempt = gate.start_shot(args.version, args.shot)
            if attempt["last_started"] is None:
                print("START/REWORK AUTH CHECKS PASS; when work actually starts record UTC + immutable receipt; target not approved")
            else:
                print("CURRENT ATTEMPT ALREADY STARTED; continue this attempt, do not rewrite its receipt; append fresh authorization for new rework")
            return
        gate.shots(args.version, args.shot)
    else:
        require(ledger["phase"] in ("V1_LOCKED","V2","COMPLETE"), "V1 not locked")
        gate.lock("V1", gate.shots("V1"))
        if args.mode == "v2":
            require(ledger["phase"] == "COMPLETE" and ledger["v2_release"], "V2 not ready for delivery")
            gate.lock("V2", gate.shots("V2"))
    print("METADATA AND DUAL REVIEW RECORD CHECKS PASS; actual identity, visual/motion review and native gates still required")


if __name__ == "__main__":
    try:
        main()
    except (Blocked, ValueError, KeyError, TypeError, OSError, ArithmeticError, jsonschema.ValidationError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        sys.exit(2)
