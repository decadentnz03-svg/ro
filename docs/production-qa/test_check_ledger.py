"""Synthetic metadata-only unit tests. No real source, visuals, or approval asserted."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import jsonschema

from check_ledger import (Blocked, Gate, assert_authority, basis, delivery_record, preflight_record,
                          shot_record, signed, stamp_utc, attempt_receipt, render_track_digest,
                          validate_revalidated_track)

ROOT = Path(__file__).parent
AUTH = {"producer": "TEST-producer", "qa5": "TEST-independent-QA", "root": "TEST-final-root"}
EARLY = "2026-01-01T00:00:00Z"
LATER = "2026-01-01T00:00:01Z"
STAMP = stamp_utc(LATER, "test only")


def isolated_record():
    """Only dummy metadata values for unit testing signature logic."""
    record = {"produced_by": AUTH["producer"], "test_payload": "NOT REAL PROOF", "review": None, "qa5_review": None}
    pin = basis(record)
    record["qa5_review"] = {"reviewer": AUTH["qa5"], "role": "qa5", "decision": "PASS",
                            "utc": EARLY, "basis_sha256": pin, "notes": "synthetic unit test"}
    record["review"] = {"reviewer": AUTH["root"], "role": "root", "decision": "PASS",
                        "utc": LATER, "basis_sha256": pin, "notes": "synthetic unit test"}
    return record


def draft():
    return json.loads((ROOT/"ledger.template.json").read_text())


def sequence_ledger():
    l = draft()
    l["authority"] = AUTH.copy()
    l["episode"] = "TEST-EP-ONLY"
    l["shots"] = [{"id": f"S{i}", "first": i-1, "last": i-1, "v1": {}, "v2": None, "v1_attempts": [], "v2_attempts": []}
                  for i in range(1,4)]
    return l


class IndependentReviewTests(unittest.TestCase):
    def test_draft_schema_and_empty_preflight(self):
        schema = json.loads((ROOT/"ledger.schema.json").read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
        jsonschema.Draft202012Validator(schema).validate(draft())
        with self.assertRaisesRegex(Blocked, "source/project base incomplete"):
            Gate(draft(), ROOT).preflight()

    def test_same_basis_excludes_both_reviews(self):
        r = isolated_record()
        self.assertEqual(basis(r), r["qa5_review"]["basis_sha256"])
        self.assertEqual(basis(r), r["review"]["basis_sha256"])
        self.assertEqual(signed(r, "test", AUTH)[1], STAMP)

    def test_absent_qa5(self):
        r = isolated_record()
        r["qa5_review"] = None
        with self.assertRaisesRegex(Blocked, "qa5 PASS"):
            signed(r, "test", AUTH)

    def test_mismatched_role_and_identity(self):
        for field, value in (("role", "root"), ("reviewer", AUTH["producer"])):
            r = isolated_record()
            r["qa5_review"][field] = value
            with self.assertRaisesRegex(Blocked, "qa5 PASS"):
                signed(r, "test", AUTH)

    def test_equal_reviewer_producer_or_root(self):
        for bad in ({"producer": "X", "qa5": "x", "root": "Y"},
                    {"producer": "X", "qa5": "Y", "root": "Y"}):
            with self.assertRaisesRegex(Blocked, "distinct identities"):
                assert_authority(bad)

    def test_wrong_producer(self):
        r = isolated_record()
        r["produced_by"] = AUTH["qa5"]
        with self.assertRaisesRegex(Blocked, "wrong producer"):
            signed(r, "test", AUTH)

    def test_stale_hashes_or_mutation(self):
        for role in ("qa5_review", "review"):
            r = isolated_record()
            r[role]["basis_sha256"] = "0"*64
            with self.assertRaisesRegex(Blocked, "reviewed record changed"):
                signed(r, "test", AUTH)
        r = isolated_record()
        r["test_payload"] += " updated"
        with self.assertRaisesRegex(Blocked, "reviewed record changed"):
            signed(r, "test", AUTH)

    def test_root_cannot_precede_qa(self):
        r = isolated_record()
        r["qa5_review"]["utc"] = LATER
        r["review"]["utc"] = EARLY
        with self.assertRaisesRegex(Blocked, "predates QA5"):
            signed(r, "test", AUTH)

    def test_preflight_plan_mutation_changes_basis(self):
        l = sequence_ledger()
        l["preflight"] = {"status": "DRAFT"}
        a = basis(preflight_record(l))
        l["shots"][0]["intent"] = "changed test-only plan"
        self.assertNotEqual(basis(preflight_record(l)), a)

    def test_na_needs_evidence_and_cannot_waive_source(self):
        gate = Gate(draft(), ROOT)
        row = {"status": "N/A", "na_kind": "occluded_in_source", "reason":"test absent proof", "evidence": None}
        with self.assertRaisesRegex(Blocked, "no review evidence"):
            gate.checks({"camera": row}, "test")
        row["evidence"] = {"path": "NOT A REAL FILE", "sha256": "0"*64}
        with self.assertRaisesRegex(Blocked, "not a permissible"):
            gate.checks({"source_bytes": row}, "test", always_pass=("source_bytes",))

    def test_all_open_issues_block_prior_shot_even_minor(self):
        l = sequence_ledger()
        l["shots"][0]["v1"] = {"status": "PASS", "checks": {}}
        l["issues"] = [{"id":"TEST-ISSUE", "shot_id":"S1", "version":"V1", "status":"OPEN", "severity":"minor"}]
        g = Gate(l, ROOT)
        g.authorized_after["V1"] = STAMP
        with patch.object(g, "context", return_value={}):
            with self.assertRaisesRegex(Blocked, "open error"):
                g.start_shot("V1", "S2")

    def test_incoming_cut_sequencing_no_forward_cut_needed(self):
        g = Gate(sequence_ledger(), ROOT)
        g.authorized_after["V1"] = STAMP
        with patch.object(g, "shot", return_value=STAMP) as internal, patch.object(g, "context", return_value={"mock_current":True}):
            # Mock internal PASS timestamps only to test prior-shot sequencing.
            self.assertEqual(g.prerequisites("V1", "S1"), {"mock_current": True})
            internal.assert_not_called()
            self.assertEqual(g.prerequisites("V1", "S2"), {"mock_current": True})
            self.assertEqual(internal.call_count, 1)
            with self.assertRaisesRegex(Blocked, "one cut sheet required"):
                g.prerequisites("V1", "S3")
            with patch.object(g, "cut", return_value=STAMP) as incoming:
                self.assertEqual(g.prerequisites("V1", "S3"), {"mock_current": True})
                self.assertEqual(incoming.call_args.args[0]["id"], "S1")
                self.assertEqual(incoming.call_args.args[1]["id"], "S2")

    def test_new_issue_changes_shot_and_delivery_basis(self):
        l=sequence_ledger()
        l["preflight"]={"status":"DRAFT"}
        l["v1_lock"]={"produced_by":AUTH["producer"]}
        shot=l["shots"][0]
        old_shot=basis(shot_record(l,shot,"V1"))
        old_full=basis(delivery_record(l,"V1"))
        l["issues"].append({"id":"TEST-NEW","shot_id":"S1","version":"V1","status":"OPEN"})
        self.assertNotEqual(old_shot,basis(shot_record(l,shot,"V1")))
        self.assertNotEqual(old_full,basis(delivery_record(l,"V1")))

    def test_stale_inbound_cut_hash(self):
        l = sequence_ledger()
        l["preflight"] = {"status":"DRAFT"}
        l["cuts"] = [{"left_shot":"S1", "right_shot":"S2", "version":"V1", "before":[0], "after":[1],
                      "short_edge_reason":"synthetic one-frame metadata test", "checks":{},
                      "left_shot_basis_sha256":"0"*64, "right_shot_basis_sha256":"0"*64}]
        g = Gate(l, ROOT)
        with self.assertRaisesRegex(Blocked, "current approved adjacent shot versions"):
            g.cut(l["shots"][0], l["shots"][1], "V1", STAMP, STAMP)


def test_time(second):
    return f"2026-01-01T00:00:{second:02d}Z"


def test_sign(record, qa, root):
    """Synthetic role/timestamp metadata only; not real signoff."""
    h = basis(record)
    for field, role, t in (("qa5_review", "qa5", qa), ("review", "root", root)):
        record[field] = {"reviewer": AUTH[role], "role":role, "decision":"PASS", "utc":test_time(t),
                         "basis_sha256":h, "notes":"UNIT TEST ONLY; no source or output exists"}


class AttemptHistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.l = sequence_ledger()
        self.g = Gate(self.l, self.path)
        self.s1, self.s2, self.s3 = self.l["shots"]
        self.scope = self.write("scope.test.json", {"test_only":True, "no_visual_evidence":True})
        self.refresh_preflight(1,2,"initial")

    def write(self, name, data):
        p = self.path / name
        p.write_text(json.dumps(data, sort_keys=True), encoding="utf-8")
        return {"path":name, "sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

    def refresh_preflight(self, qa, root, label):
        self.l["preflight"]={"status":"PASS","produced_by":AUTH["producer"],"label_test_only":label}
        r=preflight_record(self.l)
        test_sign(r, qa, root)
        self.l["preflight"]["qa5_review"]=r["qa5_review"]
        self.l["preflight"]["review"]=r["review"]
        self.g.authorized_after["V1"]=stamp_utc(test_time(root), "synthetic")

    def attempt(self, shot, mode, context, qa, root, start, retained=None, void=None):
        # The test archives actual JSON metadata, NEVER a source frame, video or real approval.
        history=shot["v1_attempts"]
        num=len(history)+1
        prior=history[-1]["receipt"]["sha256"] if history else None
        auth={"episode":self.l["episode"],"shot_id":shot["id"],"version":"V1","attempt_index":num,
              "produced_by":AUTH["producer"],"mode":mode,"prior_receipt_sha256":prior,
              "prerequisites":copy.deepcopy(context),"scope_reason":"test only","scope_evidence":self.scope,
              "retained_from":retained}
        test_sign(auth,qa,root)
        item={"authorization":auth,"attempt_started_utc":test_time(start) if start is not None else None,
              "voided_utc":test_time(void) if void is not None else None,
              "void_reason":"unit test never started" if void is not None else None, "receipt":None}
        if start is not None or void is not None:
            item["receipt"]=self.write(f"{shot['id']}-{num}.test-receipt.json",attempt_receipt(item))
        history.append(item)
        return item

    def proof(self, shot, first, qa, root, pairs=None):
        # Minimal synthetic metadata fixture for timing/basis tests, not a schema-level episode PASS.
        shot["v1"]={"produced_by":AUTH["producer"],"status":"PASS","started_utc":test_time(first)}
        if pairs:
            shot["v1"]["pairs"]=pairs
        record=shot_record(self.l,shot,"V1")
        test_sign(record,qa,root)
        shot["v1"]["review"]=record["review"]
        shot["v1"]["qa5_review"]=record["qa5_review"]
        return record

    def frame_manifest(self):
        # Fake hash labels in a metadata-only fixture; no file purporting to be an image exists.
        return {"source_sha256":"a"*64,"shot_id":"S2","version":"V1","rows":[
            {"ordinal":1,"source_pts":90,"source_elapsed":"1/30","render_elapsed":"1/30",
             "source":{"path":"NO-SOURCE-IMAGE.test","sha256":"b"*64},
             "render":{"path":"NO-RENDER-IMAGE.test","sha256":"c"*64}}]}

    def test_late_s1_rework_then_revalidate_s2_preserves_actual_start(self):
        c1=self.g.context("V1",0)
        self.attempt(self.s1,"BUILD",c1,3,4,5)
        self.proof(self.s1,5,6,7)
        self.assertEqual(self.g.shot_timing(self.s1,"V1",c1,stamp_utc(test_time(6),"test"))["first_started"], test_time(5))

        c2=self.g.context("V1",1)
        old_s2=self.attempt(self.s2,"BUILD",c2,8,9,10)
        old_receipt=old_s2["receipt"].copy()
        pairs=self.frame_manifest()
        pair_file=self.write("approved-pairs.test.json",pairs)
        old_record=self.proof(self.s2,10,11,12,pair_file)
        archive=self.write("old-approved-shot.test.json",old_record)
        self.g.shot_timing(self.s2,"V1",c2,stamp_utc(test_time(11),"test"))

        # Late S1 issue. A correction attempt has its own new start authorization.
        self.l["issues"].append({"id":"TEST-LATE","shot_id":"S1","version":"V1","status":"FIXED","test_only":True})
        self.attempt(self.s1,"RERENDER",c1,13,14,15)
        self.proof(self.s1,5,16,17)
        self.assertEqual(self.g.shot_timing(self.s1,"V1",c1,stamp_utc(test_time(16),"test"))["first_started"], test_time(5))
        c2new=self.g.context("V1",1)
        self.assertNotEqual(c2new,c2)
        with self.assertRaisesRegex(Blocked,"stale current attempt authorization"):
            self.g.attempts(self.s2,"V1",c2new)

        # Exact old frame track retained: QA approves fresh scope, not fake re-render or backdate.
        retained={"approved_shot_record":archive,"render_track_sha256":render_track_digest(pairs)}
        self.attempt(self.s2,"REVALIDATE_ONLY",c2new,18,19,20,retained)
        self.proof(self.s2,10,21,22,pair_file)
        got=self.g.shot_timing(self.s2,"V1",c2new,stamp_utc(test_time(21),"test"))
        self.assertEqual(got["first_started"],test_time(10))
        self.assertEqual(got["last_started"],stamp_utc(test_time(20),"test"))
        self.assertEqual(self.s2["v1_attempts"][0]["receipt"],old_receipt)
        validate_revalidated_track(got,pairs,"test")
        changed=copy.deepcopy(pairs)
        changed["rows"][0]["render"]["sha256"]="d"*64
        with self.assertRaisesRegex(Blocked,"rerender authorization needed"):
            validate_revalidated_track(got,changed,"test")
        self.s2["v1"]["started_utc"]=test_time(20)
        with self.assertRaisesRegex(Blocked,"first start was rewritten"):
            self.g.shot_timing(self.s2,"V1",c2new,stamp_utc(test_time(21),"test"))

    def test_preflight_source_spec_base_refresh_retains_prior_start(self):
        c=self.g.context("V1",0)
        a=self.attempt(self.s1,"BUILD",c,3,4,5)
        first_receipt=a["receipt"].copy()
        self.proof(self.s1,5,6,7)
        self.l["source"]={"test_only":"new source metadata"}
        self.l["base"]={"test_only":"new base metadata"}
        self.s1["camera_spec"]="changed synthetic spec"
        self.refresh_preflight(8,9,"refreshed")
        cnew=self.g.context("V1",0)
        with self.assertRaisesRegex(Blocked,"stale current"):
            self.g.attempts(self.s1,"V1",cnew)
        self.attempt(self.s1,"RERENDER",cnew,10,11,12)
        self.proof(self.s1,5,13,14)
        got=self.g.shot_timing(self.s1,"V1",cnew,stamp_utc(test_time(13),"test"))
        self.assertEqual(got["first_started"],test_time(5))
        self.assertEqual(self.s1["v1_attempts"][0]["receipt"],first_receipt)

    def test_missing_current_authorization_and_pending_without_receipt(self):
        c=self.g.context("V1",0)
        with self.assertRaisesRegex(Blocked,"missing current"):
            self.g.attempts(self.s1,"V1",c,pending_allowed=True)
        self.attempt(self.s1,"BUILD",c,3,4,None)
        self.assertIsNone(self.g.attempts(self.s1,"V1",c,pending_allowed=True)["last_started"])
        with self.assertRaisesRegex(Blocked,"unfinalized"):
            self.g.attempts(self.s1,"V1",c)

    def test_backdated_authorization_and_start(self):
        c=self.g.context("V1",0)
        self.attempt(self.s1,"BUILD",c,0,1,3)
        with self.assertRaisesRegex(Blocked,"backdated attempt authorization"):
            self.g.attempts(self.s1,"V1",c)
        self.s1["v1_attempts"]=[]
        self.attempt(self.s1,"BUILD",c,3,4,3)
        self.g.cache.clear()
        with self.assertRaisesRegex(Blocked,"forged/backdated attempt time"):
            self.g.attempts(self.s1,"V1",c)

    def test_modifying_historical_receipt_detected_by_next_signed_chain(self):
        c=self.g.context("V1",0)
        a=self.attempt(self.s1,"BUILD",c,3,4,5)
        self.attempt(self.s1,"RERENDER",c,7,8,9)
        self.g.attempts(self.s1,"V1",c)
        a["attempt_started_utc"]=test_time(6)
        # Even if a new internally consistent receipt is created, it does not match the next authorization's signed link.
        a["receipt"]=self.write("tampered.test-receipt.json",attempt_receipt(a))
        with self.assertRaisesRegex(Blocked,"receipt chain changed"):
            self.g.attempts(self.s1,"V1",c)

    def test_receipt_content_mutation_detected(self):
        c=self.g.context("V1",0)
        a=self.attempt(self.s1,"BUILD",c,3,4,5)
        (self.path/a["receipt"]["path"]).write_text("tampered synthetic receipt")
        with self.assertRaisesRegex(Blocked,"evidence hash changed"):
            self.g.attempts(self.s1,"V1",c)

    def test_void_unstarted_authorization_not_fake_start(self):
        c=self.g.context("V1",0)
        self.attempt(self.s1,"BUILD",c,3,4,None,void=5)
        with self.assertRaisesRegex(Blocked,"current attempt was voided"):
            self.g.attempts(self.s1,"V1",c)
        self.attempt(self.s1,"BUILD",c,6,7,8)
        got=self.g.attempts(self.s1,"V1",c)
        self.assertEqual(got["first_started"],test_time(8))

    def test_same_decoded_track_new_container_or_path_not_fake_rerender(self):
        a=self.frame_manifest()
        b=copy.deepcopy(a)
        b["source_sha256"]="e"*64
        b["rows"][0]["source_pts"]=999
        b["rows"][0]["source"]["path"]="OTHER-TEST-PATH"
        self.assertEqual(render_track_digest(a),render_track_digest(b))
        b["rows"][0]["source_elapsed"]="1/31"
        self.assertNotEqual(render_track_digest(a),render_track_digest(b))


if __name__=="__main__":
    unittest.main()
