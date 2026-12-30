"""Synthetic structural tests only; no actual source/reference/cast or production PASS."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import jsonschema

from check_ledger import Blocked, basis, stamp_utc, attempt_receipt
from check_scene_ledger import (
    SceneGate, scene_preflight_record, scene_record, boundary_record, scene_spec_record,
    exact_scene_pairs, media_timeline, PHASE_FIELDS, compose_rgb, decoded_pixel_hashes, scene_delivery_record,
)

HERE=Path(__file__).parent
AUTH={"producer":"TEST-producer","qa5":"TEST-independent","root":"TEST-root"}


def time(n):
    return f"2026-01-01T00:00:{n:02d}Z"


def sign(r,q,a):
    pin=basis(r)
    for key,role,n in (("qa5_review","qa5",q),("review","root",a)):
        r[key]={"reviewer":AUTH[role],"role":role,"decision":"PASS","utc":time(n),
                "basis_sha256":pin,"notes":"SYNTHETIC metadata unit test; NOT production"}


def blank():
    return json.loads((HERE/"scene_ledger.template.json").read_text())


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
        l=blank();l["episode"]="TEST-NOT-A-VIDEO";l["authority"]=AUTH.copy();l["preflight"]={"status":"PASS","produced_by":AUTH["producer"]}
        l["shots"]=[{"id":f"A{i}","first":i-1,"last":i-1,"v1":None,"v2":None} for i in range(1,5)]
        l["scenes"]=[]
        for i,ids in enumerate((["A1","A2"],["A3"],["A4"]),1):
            first=0 if i==1 else i;last=1 if i==1 else i
            l["scenes"].append({"id":f"C{i}","first":first,"last":last,"shot_ids":ids,
                               "lead_in":None if first==0 else {"first":first-1,"last":first-1},
                               "payoff":None if last==3 else {"first":last+1,"last":last+1},
                               "intent":"test only","v1":None,"v2":None,"v1_attempts":[],"v2_attempts":[]})
        r=scene_preflight_record(l);sign(r,1,2)
        l["preflight"]["qa5_review"]=r["qa5_review"];l["preflight"]["review"]=r["review"]
        self.l=l;self.g=SceneGate(l,self.root);self.g.authorized_after["V1"]=stamp_utc(time(2),"test")
        self.one,self.two,self.three=l["scenes"];self.scope=self.write("test.scope.json",{"synthetic":True})

    def write(self,name,obj):
        p=self.root/name;p.write_text(json.dumps(obj,sort_keys=True))
        return {"path":name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}

    def auth(self,s,context,q,a,start=None,mode="BUILD",retained=None):
        history=s["v1_attempts"];n=len(history)+1;index=self.l["scenes"].index(s)
        auth={"episode":self.l["episode"],"scene_id":s["id"],"scene_index":index,"scene_first":s["first"],"scene_last":s["last"],
              "shot_ids":s["shot_ids"],"scene_spec_basis_sha256":basis(scene_spec_record(self.l,s)),"version":"V1","attempt_index":n,"produced_by":AUTH["producer"],
              "mode":mode,"prior_receipt_sha256":history[-1]["receipt"]["sha256"] if history else None,
              "prerequisites":copy.deepcopy(context),"scope_reason":"test only","scope_evidence":self.scope,"retained_from":retained}
        sign(auth,q,a)
        row={"authorization":auth,"attempt_started_utc":time(start) if start is not None else None,
             "voided_utc":None,"void_reason":None,"receipt":None}
        if start is not None:row["receipt"]=self.write(f"{s['id']}-{n}.test.receipt.json",attempt_receipt(row))
        history.append(row);return row

    def stamp_scene(self,s,first,q,a):
        # Minimal synthetic records solely to exercise context/sequence checks; no valid media.
        s["v1"]={"status":"PASS","produced_by":AUTH["producer"],"started_utc":time(first)}
        r=scene_record(self.l,s,"V1");sign(r,q,a);s["v1"]["qa5_review"]=r["qa5_review"];s["v1"]["review"]=r["review"]

    def test_blank_draft_and_source_preflight_blocked(self):
        schema=json.loads((HERE/"scene_ledger.schema.json").read_text())
        jsonschema.Draft202012Validator.check_schema(schema);jsonschema.Draft202012Validator(schema).validate(blank())
        with self.assertRaisesRegex(Blocked,"source/project base incomplete"):
            SceneGate(blank(),self.root).preflight()

    def test_entire_scene_dual_auth_allows_angle2_without_angle1_formal_pass(self):
        c=self.g.context("V1",0)
        self.g.validate_scene_spec=lambda scene:basis(scene_spec_record(self.l,scene))
        with self.assertRaisesRegex(Blocked,"missing scene attempt"):
            self.g.start_scene("V1","C1")
        a=self.auth(self.one,c,3,4)
        a["authorization"]["qa5_review"]=None
        with self.assertRaisesRegex(Blocked,"qa5 PASS"):
            self.g.start_scene("V1","C1")
        sign(a["authorization"],3,4)
        # Both internal angles are still literally None, no shot signatures or formal shot PASS.
        self.assertEqual(self.one["shot_ids"],["A1","A2"])
        self.assertIsNone(self.l["shots"][0]["v1"]);self.assertIsNone(self.l["shots"][1]["v1"])
        with patch.object(self.g,"internal_shot") as internal:
            self.assertIsNone(self.g.start_scene("V1","C1")["last"])
            internal.assert_not_called()
        # A signed authorization cropped to one angle must not start the scene.
        a["authorization"]["shot_ids"]=["A1"];sign(a["authorization"],3,4)
        with self.assertRaisesRegex(Blocked,"exact scene range/shots"):
            self.g.start_scene("V1","C1")

    def test_scene2_blocked_without_full_scene1_and_proof(self):
        with self.assertRaisesRegex(Blocked,"whole scene proof not passed"):
            self.g.prerequisites("V1","C2")
        c=self.g.context("V1",0);self.auth(self.one,c,3,4,5);self.stamp_scene(self.one,5,6,7)
        self.g.validate_scene_spec=lambda scene:basis(scene_spec_record(self.l,scene))
        # Synthetic metadata PASS alone: actual evidence is absent, so still not a release.
        with self.assertRaisesRegex(Blocked,"missing actual internal shot proof"):
            self.g.prerequisites("V1","C2")
        self.l["issues"]=[{"id":"TEST-LATE","scene_id":"C1","shot_id":"A1","version":"V1","status":"OPEN","severity":"minor"}]
        with self.assertRaisesRegex(Blocked,"open scene issue"):
            self.g.prerequisites("V1","C2")

    def test_scene3_requires_dual_boundary_previous_inbound_not_future_boundary(self):
        self.stamp_scene(self.one,5,6,7);self.stamp_scene(self.two,10,11,12)
        # Mock *verified* previous complete scenes only to test release sequencing.
        # No source proof, visuals or production review is claimed by this unit test.
        def approved_scene(scene,version,cur):return stamp_utc(time(7 if scene["id"]=="C1" else 12),"test")
        self.g.validate_scene_spec=lambda scene:basis(scene_spec_record(self.l,scene))
        with patch.object(self.g,"scene",side_effect=approved_scene):
            c2=self.g.prerequisites("V1","C2")
            self.assertTrue(c2["previous_scene"]);self.assertIsNone(c2["previous_inbound_boundary"])
            with self.assertRaisesRegex(Blocked,"one inbound scene boundary"):
                self.g.prerequisites("V1","C3")
            boundary={"left_scene":"C1","right_scene":"C2","left_shot":"A2","right_shot":"A3","version":"V1",
                      "produced_by":AUTH["producer"],"left_scene_basis_sha256":basis(scene_record(self.l,self.one,"V1")),
                      "right_scene_basis_sha256":basis(scene_record(self.l,self.two,"V1"))}
            self.l["scene_boundaries"]=[boundary]
            r=boundary_record(self.l,boundary);sign(r,13,14);boundary["review"]=r["review"];boundary["qa5_review"]=None
            with patch.object(self.g,"cut_evidence"):
                with self.assertRaisesRegex(Blocked,"qa5 PASS"):
                    self.g.prerequisites("V1","C3")
                boundary["qa5_review"]=r["qa5_review"]
                fresh=self.g.prerequisites("V1","C3")
                self.assertTrue(fresh["previous_inbound_boundary"])
                with self.assertRaisesRegex(Blocked,"missing scene attempt"):
                    self.g.start_scene("V1","C3")
                self.auth(self.three,fresh,15,16)
                self.assertIsNone(self.g.start_scene("V1","C3")["last"])

    def test_no_start_before_current_auth_and_immutable_receipt(self):
        self.g.validate_scene_spec=lambda scene:basis(scene_spec_record(self.l,scene))
        c=self.g.context("V1",0);a=self.auth(self.one,c,3,4,3)
        with self.assertRaisesRegex(Blocked,"backdated actual scene start"):
            self.g.start_scene("V1","C1")
        self.one["v1_attempts"]=[];self.g.cache.clear()
        a=self.auth(self.one,c,3,4,5)
        self.assertEqual(self.g.start_scene("V1","C1")["first"],time(5))
        # Change old record + current prerequisite to require new authentic authorization.
        self.l["preflight"]["extra_test_spec"]="changed"
        r=scene_preflight_record(self.l);sign(r,6,7)
        self.l["preflight"]["qa5_review"]=r["qa5_review"];self.l["preflight"]["review"]=r["review"]
        fresh=self.g.context("V1",0)
        with self.assertRaisesRegex(Blocked,"stale scene authorization"):
            self.g.start_scene("V1","C1")
        self.auth(self.one,fresh,8,9,10,"RERENDER")
        got=self.g.start_scene("V1","C1")
        self.assertEqual(got["first"],time(5));self.assertEqual(got["last"],stamp_utc(time(10),"test"))
        a["attempt_started_utc"]=time(6);a["receipt"]=self.write("tampered.test.receipt.json",attempt_receipt(a))
        with self.assertRaisesRegex(Blocked,"receipt chain changed"):
            self.g.start_scene("V1","C1")

    def test_exact_all_frame_pairs_not_a_few_stills(self):
        def row(n,sid):
            return {"shot_id":sid,"ordinal":n,"source_pts":n,"source_elapsed":f"{n}/30","render_elapsed":f"{n}/30",
                    "source":{"sha256":"a"*64},"render":{"sha256":str(n+1)*64}}
        a,b=row(0,"A1"),row(1,"A2");rows={"A1":[a],"A2":[b]}
        p={"source_sha256":"b"*64,"scene_id":"C1","version":"V1","rows":[a,b]}
        exact_scene_pairs(p,self.one,"V1","b"*64,rows)  # synthetic metadata only
        for mutate in (lambda x:x["rows"].pop(),lambda x:x["rows"][1].update(render_elapsed="0"),lambda x:x["rows"][1].update(render={"sha256":"f"*64})):
            broken=copy.deepcopy(p);mutate(broken)
            with self.assertRaises(Blocked):exact_scene_pairs(broken,self.one,"V1","b"*64,rows)

    def test_missing_full_action_phase_sheet_and_motion_evidence(self):
        self.g.frames=[{"ordinal":i,"pts":i,"elapsed":f"{i}/30"} for i in range(4)];self.g.source_hash="b"*64
        first=self.one
        base={"source_sha256":"b"*64,"scene_id":"C1","first":0,"last":1,"lead_in":None,"payoff":first["payoff"],
              "shots":[{"id":"A1","first":0,"last":0},{"id":"A2","first":1,"last":1}],
              "source_viewing":{"full_source":True,"normal_silent":True,"slow":True,"chronological":True,"method":"decoded_sequential_plus_tracking"},
              "story_intent":"synthetic test","phases":[]}
        first["intent_sheet"]=self.write("empty-phases.json",base)
        for sh in self.l["shots"]:
            sh.update({"cast_variants":[],"motion_ids":[],"asset_ids":[]})
        with self.assertRaisesRegex(Blocked,"phase sheet must cover"):
            self.g.validate_scene_spec(first)
        phase={"id":"P1","first":0,"last":1,"key_ordinals":[0,1],**{k:"test-only" for k in PHASE_FIELDS}}
        self.g.phase_sheets["C1"]={"phases":[phase]}
        proof={"action_phase_witness":self.write("missing-track.json",{"source_sha256":"b"*64,"scene_id":"C1","version":"V1","phases":[{"id":"P1","result":"PASS",**{k:"test-only" for k in PHASE_FIELDS},"evidence":{},"key_pairs":[]}]})}
        with self.assertRaisesRegex(Blocked,"explicit contact/attachment/root"):
            self.g.action_witness(first,"V1",proof,{"rows":[]})

    def test_future_prep_is_lazy_and_does_not_invalidate_current_scene(self):
        self.g.frames=[{"ordinal":i} for i in range(4)]
        for sc in self.l["scenes"]:sc["intent_sheet"]=None
        self.g.planned_scenes()  # future detailed evidence is not a global preflight requirement
        global_pin=basis(scene_preflight_record(self.l));prior_pin=basis(scene_spec_record(self.l,self.one))
        self.three["intent_sheet"]=self.scope
        self.l["shots"][-1]["camera_spec"]="new future test-only prep"
        self.assertEqual(basis(scene_preflight_record(self.l)),global_pin)
        self.assertEqual(basis(scene_spec_record(self.l,self.one)),prior_pin)
        # Prior complete release is only mocked here to reach current-source rejection.
        with patch.object(self.g,"scenes",return_value=stamp_utc(time(2),"test")):
            with self.assertRaisesRegex(Blocked,"current scene source context"):
                self.g.prerequisites("V1","C2")

    def test_planted_world_drift_cannot_reset_reference(self):
        kind="left_foot_eval_sole_gap_world_xy"
        self.g.source_hash="a"*64
        phase={"id":"P","first":0,"last":1,"actor_ids":["TEST-ACTOR"]}
        frames={i:{"source_pts":i,"source":{"sha256":"b"*64},"render":{"sha256":"c"*64}} for i in range(2)}
        rows=[]
        for i,x in enumerate((0.0,0.2)):
            rows.append({"phase_id":"P","ordinal":i,"source_pts":i,"source_sha256":"b"*64,"render_sha256":"c"*64,
                         "actor_samples":[{"actor_id":"TEST-ACTOR","visibility":"VISIBLE","reason":"synthetic arithmetic test","phase":"PLANTED",
                                           "evaluated_sole_xyz":[x,0,0.03],"world_xy":[x,0],"surface_z":0,
                                           "sole_gap_z":0.03,"plant_reference_world_xy":[0,0],"planted_drift_xy":[x,0]}]})
        rec={"source_sha256":"a"*64,"scene_id":"C1","version":"V1","tracks":{kind:rows}}
        self.g.phase_track(self.write("valid-track-test.json",rec),kind,self.one,"V1",phase,frames)
        rows[1]["actor_samples"][0].update({"plant_reference_world_xy":[0.2,0],"planted_drift_xy":[0,0]})
        with self.assertRaisesRegex(Blocked,"reference reset"):
            self.g.phase_track(self.write("reset-track-test.json",rec),kind,self.one,"V1",phase,frames)

    def test_empty_or_text_clip_cannot_pass_real_probe(self):
        empty=self.root/"empty.mp4";empty.write_bytes(b"")
        e={"path":empty.name,"sha256":hashlib.sha256(b"").hexdigest()}
        with self.assertRaisesRegex(Blocked,"empty evidence"):
            self.g.probe(e)
        fake=self.root/"not-a-video.mp4";fake.write_text("SYNTHETIC INVALID FILE")
        with self.assertRaisesRegex(Blocked,"decodable video"):
            media_timeline(fake)

    def test_exact_decoded_pixel_binding_rejects_unrelated_valid_still(self):
        # Two tiny valid synthetic clips, not any source/reference or native render.
        ev={}
        for tag,color in (("source","gray"),("render","red")):
            movie=self.root/f"{tag}.test.mkv"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=c={color}:s=16x16:r=2","-frames:v","2","-c:v","ffv1",str(movie)],check=True)
            subprocess.run(["ffmpeg","-v","error","-i",str(movie),"-fps_mode","passthrough","-pix_fmt","rgb24",str(self.root/f"{tag}-%02d.png")],check=True)
            ev[tag]={"path":movie.name,"sha256":hashlib.sha256(movie.read_bytes()).hexdigest()}
        self.g.l["source"]={"width":16,"height":16,"video":ev["source"]}
        self.g.frames=[{"ordinal":0},{"ordinal":1}]
        rows=[]
        for i in range(2):
            row={"ordinal":i}
            for tag in ("source","render"):
                p=self.root/f"{tag}-{i+1:02d}.png";row[tag]={"path":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
            rows.append(row)
        aggregate={"rows":rows};proof={"full_scene_render":ev["render"]}
        self.g.check_scene_decoded_frames(self.one,proof,aggregate)
        bad=copy.deepcopy(aggregate);bad["rows"][0]["render"]=bad["rows"][0]["source"]
        with self.assertRaisesRegex(Blocked,"render witness image pixels not actual"):
            self.g.check_scene_decoded_frames(self.one,proof,bad)

    def test_scene_cli_complete_two_angles_synthetic_only(self):
        # A fully synthetic two-frame color fixture exercises real schema + CLI,
        # not a real story/source/Blender render or production signoff.
        schema=json.loads((HERE/"scene_ledger.schema.json").read_text());defs=schema["$defs"]
        test_ev=self.write("test-meta.json",{"unit_test":True})
        def ev(p):
            return {"path":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
        movies={}
        for tag,color in (("source","gray"),("render","red")):
            p=self.root/f"cli-{tag}.mkv"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=c={color}:s=16x16:r=2","-frames:v","2","-c:v","ffv1",str(p)],check=True)
            movies[tag]=ev(p)
            subprocess.run(["ffmpeg","-v","error","-i",str(p),"-fps_mode","passthrough","-pix_fmt","rgb24",str(self.root/f"cli-{tag}-%02d.png")],check=True)
        for i in (1,2):
            compose_rgb(self.root/f"cli-source-{i:02d}.png",self.root/f"cli-render-{i:02d}.png").save(self.root/f"cli-composite-{i:02d}.png")
        for tag,rate in (("normal",2),("slow",1)):
            p=self.root/f"cli-{tag}.mkv"
            subprocess.run(["ffmpeg","-v","error","-framerate",str(rate),"-i",str(self.root/"cli-composite-%02d.png"),"-frames:v","2","-c:v","ffv1","-pix_fmt","bgr0",str(p)],check=True)
            movies[tag]=ev(p)
            wrong=self.root/f"cli-wrong-{tag}.mkv"
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color=c=blue:s=32x16:r={rate}","-frames:v","2","-c:v","ffv1",str(wrong)],check=True)
            movies["wrong_"+tag]=ev(wrong)
        wrong=self.root/"cli-wrong-final.mkv"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=blue:s=16x16:r=2","-frames:v","2","-c:v","ffv1",str(wrong)],check=True)
        movies["wrong_final"]=ev(wrong)
        slow_src=self.root/"cli-source-slow.mkv"
        subprocess.run(["ffmpeg","-v","error","-framerate","1","-i",str(self.root/"cli-source-%02d.png"),"-frames:v","2","-c:v","ffv1","-pix_fmt","bgr0",str(slow_src)],check=True)
        movies["source_slow"]=ev(slow_src)
        src=media_timeline(self.root/movies["source"]["path"])
        frames=[{"ordinal":i,"pts":pts,"elapsed":str(src["elapsed"][i])} for i,pts in enumerate(src["pts"])]
        l=blank();l.update({"episode":"SYNTHETIC-CLI-ONLY","phase":"V1","authority":AUTH.copy()})
        l["source"]={"video":movies["source"],"pts_manifest":self.write("cli-pts.json",{"source_sha256":movies["source"]["sha256"],"time_base":str(src["time_base"]),"frames":frames}),
                     "width":16,"height":16,"cadence":"2 fps synthetic test","story_intent":"synthetic only","duration_seconds":"1"}
        l["base"]={"project_repo":"SYNTHETIC","project_commit":"TEST","workspace_branch":"TEST","t1_used":False,"t1_commit":None,"t1_sha256":None,"base_preserved":True}
        def checks(keys):
            return {k:{"status":"PASS","reason":"synthetic test only","na_kind":None,"evidence":test_ev} for k in keys}
        rows=[]
        for i in range(2):
            sid=f"A{i+1}";r={"ordinal":i,"source_pts":frames[i]["pts"],"source_elapsed":frames[i]["elapsed"],"render_elapsed":frames[i]["elapsed"],
                              "source":ev(self.root/f"cli-source-{i+1:02d}.png"),"render":ev(self.root/f"cli-render-{i+1:02d}.png")}
            plan={k:"synthetic test" for k in ("intent","camera_spec","action_spec","environment_lighting_spec","props_and_states","continuity_in","continuity_out","interpolation_spec")}
            plan.update({"id":sid,"first":i,"last":i,"comedy":{"intent":"test","audience_sees":"test","setup":None,"reaction":None,"hold":None,"payoff":None,"not_applicable_reason":"synthetic"}, "cast_variants":[],"motion_ids":[],"asset_ids":[],"critical_beats":[],"v1":None,"v2":None})
            l["shots"].append(plan);rows.append({"shot_id":sid,**r})
        scene={"id":"C1","first":0,"last":1,"shot_ids":["A1","A2"],"lead_in":None,"payoff":None,"intent":"synthetic","v1":None,"v2":None,"v1_attempts":[],"v2_attempts":[]}
        phases=[{"id":"P1","first":0,"last":1,"key_ordinals":[0,1],"actor_ids":[],**{k:"synthetic test only" for k in PHASE_FIELDS}}]
        context_frames=self.write("cli-source-context.json",{"source_sha256":l["source"]["video"]["sha256"],"scene_id":"C1","first":0,"last":1,"rows":[
            {"ordinal":r["ordinal"],"source_pts":r["source_pts"],"elapsed":r["source_elapsed"],"source":r["source"]} for r in rows]})
        scene["intent_sheet"]=self.write("cli-intent.json",{"source_sha256":l["source"]["video"]["sha256"],"scene_id":"C1","first":0,"last":1,"lead_in":None,"payoff":None,
            "shots":[{"id":"A1","first":0,"last":0},{"id":"A2","first":1,"last":1}],
            "story_intent":"synthetic test","source_viewing":{"full_source":True,"normal_silent":True,"slow":True,"chronological":True,"method":"decoded_sequential_plus_tracking"},
            "source_context":{"frames":context_frames,"normal_silent_clip":movies["source"],"slow_silent_clip":movies["source_slow"],"slow_factor":"2"},"phases":phases})
        l["scenes"]=[scene]
        l["preflight"]={"status":"PASS","produced_by":AUTH["producer"],"source_analysis":test_ev,"story_and_shot_spec":test_ev,"cast_rig_misc_audit":test_ev,"map_base_audit":test_ev,"asset_audit":test_ev,
                       "checks":checks(defs["preflight"]["properties"]["checks"]["required"]),"qa5_review":None,"review":None}
        r=scene_preflight_record(l);sign(r,1,2);l["preflight"]["qa5_review"]=r["qa5_review"];l["preflight"]["review"]=r["review"]
        g=SceneGate(l,self.root);g.preflight()
        context=g.context("V1",0)
        auth={"episode":l["episode"],"scene_id":"C1","scene_index":0,"scene_first":0,"scene_last":1,"shot_ids":["A1","A2"],"scene_spec_basis_sha256":basis(scene_spec_record(l,scene)),"version":"V1","attempt_index":1,
              "produced_by":AUTH["producer"],"mode":"BUILD","prior_receipt_sha256":None,"prerequisites":context,"scope_reason":"synthetic test","scope_evidence":test_ev,"retained_from":None}
        sign(auth,3,4);attempt={"authorization":auth,"attempt_started_utc":None,"voided_utc":None,"void_reason":None,"receipt":None};scene["v1_attempts"]=[attempt]
        self.assertIsNone(g.start_scene("V1","C1")["last"])  # both angles still unbuilt
        attempt["attempt_started_utc"]=time(5);attempt["receipt"]=self.write("cli-scene-receipt.json",attempt_receipt(attempt))
        for shot,row in zip(l["shots"],rows):
            sid=shot["id"];frame=row["ordinal"]
            pair_ev=self.write(f"{sid}-pairs.json",{"source_sha256":l["source"]["video"]["sha256"],"shot_id":sid,"version":"V1","rows":[{k:v for k,v in row.items() if k!="shot_id"}]})
            shot["v1"]={k:test_ev for k in ("native_rig_proof","checkpoint","landmark_pose_track","physical_contact_state","interpolation_witness")}
            shot["v1"].update({"status":"EVIDENCE_READY","pairs":pair_ev,"motion_comparison":movies["normal"],"misc_switches":self.write(f"{sid}-misc.json",{"shot_id":sid,"version":"V1","actors":[]}),
                               "key_ordinals":[frame],"version_ids":{k:"TEST" for k in defs["version_ids"]["required"]},"checks":checks(defs["checks"]["required"]),"produced_by":AUTH["producer"]})
        def kpair(r):return {"ordinal":r["ordinal"],"source_sha256":r["source"]["sha256"],"render_sha256":r["render"]["sha256"]}
        cproof=self.write("cli-cut.json",{"left_shot":"A1","right_shot":"A2","version":"V1","before":[kpair(rows[0])],"after":[kpair(rows[1])]})
        l["cuts"]=[{"left_shot":"A1","right_shot":"A2","version":"V1","before":[0],"after":[1],"short_edge_reason":"synthetic one-frame angles",
                    "checks":checks(defs["internal_cut"]["properties"]["checks"]["required"]),"proof":cproof,"produced_by":AUTH["producer"]}]
        agg=self.write("cli-scene-pairs.json",{"source_sha256":l["source"]["video"]["sha256"],"scene_id":"C1","version":"V1","rows":rows})
        track_ids=("hand_prop_track","native_attachment_distal_endpoint","root_vs_camera_world_track","left_foot_eval_sole_gap_world_xy","right_foot_eval_sole_gap_world_xy","phase_motion")
        track=self.write("cli-tracks.json",{"source_sha256":l["source"]["video"]["sha256"],"scene_id":"C1","version":"V1",
            "tracks":{k:[{**kpair(r),"source_pts":r["source_pts"],"phase_id":"P1","actor_samples":[{"actor_id":None,"visibility":"NOT_APPLICABLE","reason":"synthetic color fixture; no actors"}]} for r in rows] for k in track_ids}})
        witness=self.write("cli-action.json",{"source_sha256":l["source"]["video"]["sha256"],"scene_id":"C1","version":"V1","phases":[{"id":"P1","result":"PASS",**{k:"synthetic" for k in PHASE_FIELDS},"key_pairs":[kpair(x) for x in rows],
            "evidence":{k:track for k in track_ids}}]})
        scene_review=self.write("cli-review.json",{"normal_silent":True,"slow":True,"chronological":True,"intent_understood":True,"method":"decoded_sequential_plus_tracking","notes":"synthetic unit test",
                                                  "normal_sha256":movies["normal"]["sha256"],"slow_sha256":movies["slow"]["sha256"],"pairs_sha256":agg["sha256"]})
        scene["v1"]={"status":"PASS","produced_by":AUTH["producer"],"started_utc":time(5),"scene_pairs":agg,"native_scene":test_ev,"checkpoint":test_ev,"full_scene_render":movies["render"],"normal_silent_comparison":movies["normal"],"slow_comparison":movies["slow"],"slow_factor":"2","action_phase_witness":witness,"scene_review_motion":scene_review,"qa5_review":None,"review":None}
        r=scene_record(l,scene,"V1");sign(r,6,7);scene["v1"]["qa5_review"]=r["qa5_review"];scene["v1"]["review"]=r["review"]
        jsonschema.Draft202012Validator(schema).validate(l)
        ledger=self.root/"scene-ledger-synthetic.json";ledger.write_text(json.dumps(l))
        proc=subprocess.run([sys.executable,str(HERE/"check_scene_ledger.py"),str(ledger),"--mode","scene","--scene","C1"],text=True,capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        self.assertIn("actual intent",proc.stdout)
        # Even with re-signed test metadata, unrelated same-length silent media cannot pass.
        for key,wrong_tag,review_key in (("normal_silent_comparison","wrong_normal","normal_sha256"),("slow_comparison","wrong_slow","slow_sha256")):
            bad=copy.deepcopy(l);bs=bad["scenes"][0];bs["v1"][key]=movies[wrong_tag]
            review=json.loads((self.root/scene_review["path"]).read_text());review[review_key]=movies[wrong_tag]["sha256"]
            bs["v1"]["scene_review_motion"]=self.write(f"cli-wrong-review-{wrong_tag}.json",review)
            rec=scene_record(bad,bs,"V1");sign(rec,6,7);bs["v1"]["qa5_review"]=rec["qa5_review"];bs["v1"]["review"]=rec["review"]
            ledger.write_text(json.dumps(bad))
            proc=subprocess.run([sys.executable,str(HERE/"check_scene_ledger.py"),str(ledger),"--mode","scene","--scene","C1"],text=True,capture_output=True)
            self.assertNotEqual(proc.returncode,0);self.assertIn("decoded comparison pixels",proc.stderr)
        # Source context also cannot be swapped for unrelated valid silent media with identical PTS.
        bad=copy.deepcopy(l);bs=bad["scenes"][0];sheet=json.loads((self.root/bs["intent_sheet"]["path"]).read_text())
        sheet["source_context"]["normal_silent_clip"]=movies["wrong_final"];bs["intent_sheet"]=self.write("cli-wrong-context.json",sheet)
        rec=scene_preflight_record(bad);sign(rec,1,2);bad["preflight"]["qa5_review"]=rec["qa5_review"];bad["preflight"]["review"]=rec["review"]
        ledger.write_text(json.dumps(bad));proc=subprocess.run([sys.executable,str(HERE/"check_scene_ledger.py"),str(ledger),"--mode","prerequisites","--scene","C1"],text=True,capture_output=True)
        self.assertNotEqual(proc.returncode,0);self.assertIn("source context playback not actual",proc.stderr)
        # Full-episode approved master must be exact concatenation of the scene pixels, not just same duration.
        inv=self.write("cli-invariants.json",{k:"TEST" for k in ("timeline_pts","camera","cast_appearance","native_rigs","misc_timing","pose_and_actions","prop_and_layout","continuity","cause_state","interpolation")})
        states=self.write("cli-states.json",{"source_sha256":l["source"]["video"]["sha256"],"events":[]})
        l["phase"]="V1_LOCKED";l["v1_lock"]={"invariants":inv,"scene":test_ev,"full_render":movies["render"],"native_gate":test_ev,"review":None,"qa5_review":None,"produced_by":AUTH["producer"],"causal_state_ledger":states,"muted_phone_review":test_ev,"clean_reopen_rerender":test_ev}
        rec=scene_delivery_record(l,"V1");sign(rec,8,9);l["v1_lock"]["review"]=rec["review"];l["v1_lock"]["qa5_review"]=rec["qa5_review"]
        ledger.write_text(json.dumps(l));proc=subprocess.run([sys.executable,str(HERE/"check_scene_ledger.py"),str(ledger),"--mode","v1"],text=True,capture_output=True)
        self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)
        l["v1_lock"]["full_render"]=movies["wrong_final"];rec=scene_delivery_record(l,"V1");sign(rec,8,9);l["v1_lock"]["review"]=rec["review"];l["v1_lock"]["qa5_review"]=rec["qa5_review"]
        ledger.write_text(json.dumps(l));proc=subprocess.run([sys.executable,str(HERE/"check_scene_ledger.py"),str(ledger),"--mode","v1"],text=True,capture_output=True)
        self.assertNotEqual(proc.returncode,0);self.assertIn("final episode clip pixels not exact",proc.stderr)

    def test_lossless_rgb_mp4_precise_30_and_60_cadence(self):
        from PIL import Image
        for i,color in enumerate(((5,95,177),(211,31,70))):
            Image.new("RGB",(16,16),color).save(self.root/f"cfr-{i:02d}.png")
        expected=[hashlib.sha256(Image.open(self.root/f"cfr-{i:02d}.png").convert("RGB").tobytes()).hexdigest() for i in range(2)]
        for fps in (30,60):
            out=self.root/f"lossless-{fps}.mp4"
            subprocess.run(["ffmpeg","-v","error","-framerate",str(fps),"-start_number","0","-i",str(self.root/"cfr-%02d.png"),
                            "-frames:v","2","-c:v","libx264rgb","-crf","0","-preset","ultrafast","-pix_fmt","rgb24","-video_track_timescale","60000","-fps_mode","passthrough",str(out)],check=True)
            self.assertEqual(media_timeline(out)["elapsed"][1],__import__("fractions").Fraction(1,fps))
            self.assertEqual(decoded_pixel_hashes(out),expected)

    def test_actual_ffprobe_timing_uses_synthetic_fixture_only(self):
        # Tiny generated color fixture is solely a media validator test, not a production clip.
        p=self.root/"synthetic-test.mkv"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=gray:s=16x16:r=2","-frames:v","2","-c:v","ffv1",str(p)],check=True)
        m=media_timeline(p);self.assertEqual([str(x) for x in m["elapsed"]],["0","1/2"])
        self.g.frames=[{"elapsed":"0"},{"elapsed":"1/2"}]
        ev={"path":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
        self.g.clip(ev,0,1,silent=True)
        self.g.frames[1]["elapsed"]="1/3"
        with self.assertRaisesRegex(Blocked,"wrong displayed PTS"):
            self.g.clip(ev,0,1,silent=True)


if __name__=="__main__":unittest.main()
