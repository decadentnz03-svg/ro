"""Synthetic metadata-only unit tests. No real source, visuals, or approval asserted."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import jsonschema

from check_ledger import Blocked, Gate, assert_authority, basis, delivery_record, preflight_record, shot_record, signed, stamp_utc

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
    l["shots"] = [{"id": f"S{i}", "first": i-1, "last": i-1, "v1": {}, "v2": None}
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
        with self.assertRaisesRegex(Blocked, "open error"):
            g.start_shot("V1", "S2")

    def test_incoming_cut_sequencing_no_forward_cut_needed(self):
        g = Gate(sequence_ledger(), ROOT)
        g.authorized_after["V1"] = STAMP
        with patch.object(g, "shot", return_value=STAMP) as internal:
            # These mock internal PASS timestamps only test the sequencing method,
            # never validate or generate a visual source/render.
            self.assertEqual(g.start_shot("V1", "S1"), STAMP)
            internal.assert_not_called()
            self.assertEqual(g.start_shot("V1", "S2"), STAMP)
            self.assertEqual(internal.call_count, 1)
            with self.assertRaisesRegex(Blocked, "one cut sheet required"):
                g.start_shot("V1", "S3")
            with patch.object(g, "cut", return_value=STAMP) as incoming:
                self.assertEqual(g.start_shot("V1", "S3"), STAMP)
                self.assertEqual(incoming.call_args.args[0]["id"], "S1")
                self.assertEqual(incoming.call_args.args[1]["id"], "S2")

    def test_production_cannot_precede_authorization(self):
        l = sequence_ledger()
        l["preflight"] = {"status":"DRAFT"}
        l["shots"][0]["v1"] = {"status":"PASS", "checks":{}, "produced_by":AUTH["producer"],
                               "started_utc":EARLY, "review":None, "qa5_review":None}
        shot = l["shots"][0]
        r = isolated_record()
        pin = basis(shot_record(l, shot, "V1"))
        for field in ("review","qa5_review"):
            shot["v1"][field] = {**r[field],"basis_sha256":pin,"utc":LATER}
        g = Gate(l, ROOT)
        with self.assertRaisesRegex(Blocked, "build started before"):
            g.shot(shot, "V1", STAMP)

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


if __name__=="__main__":
    unittest.main()
