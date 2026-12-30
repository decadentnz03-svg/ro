"""CLI integration test with synthetic cubes only. No reference footage or real cast render."""
import copy
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

FIXTURE = r"""
import bpy, json, sys
from pathlib import Path
from mesh_intersection_review import cast_registry_fingerprint
work=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
root=bpy.data.objects.new("TEST_CastRoot",None)
bpy.context.collection.objects.link(root)
root["qa_actor_id"]="TEST_ACTOR"
def cube(name,size,location,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=size, location=location)
    o=bpy.context.object
    o.name=name
    if parent: o.parent=parent
    return o
body=cube("TEST_Body",2,(0,0,0),root)
hand=cube("TEST_Hand",.8,(3,0,0),root)
stairs=cube("TEST_Stair",1.2,(.8,0,0))
prop=cube("TEST_Prop",.5,(3.3,0,0))
actor={"id":"TEST_ACTOR","name":"Synthetic actor only","root":root.name,
       "asset_version":"TEST-v1","appearance_variant":"TEST-variant","objects":[root.name,body.name,hand.name]}
actor["expected_fingerprint"]=cast_registry_fingerprint(actor,[root,body,hand])
config={"mode":"SYNTHETIC_TEST","episode_id":"NOT_AN_EPISODE","shot_id":"SYNTHETIC_CUBES","progress":"unit test only",
        "samples":[{"id":"TEST_FRAME","frame":1,"subframe":0}],
        "actors":[actor],
        "obstacles":[{"object":stairs.name,"kind":"architecture","closed_solid":True},
                     {"object":prop.name,"kind":"small_prop","closed_solid":True}],
        "intentional_prop_overlaps":[{"actor_id":actor["id"],"actor_mesh":hand.name,"obstacle":prop.name,
                                     "sample_ids":["TEST_FRAME"],"reason":"Synthetic grip is intentionally overlapping",
                                     "source_evidence":"SYNTHETIC TEST ONLY; no source video"}]}
(work/"config.json").write_text(json.dumps(config))
bpy.ops.wm.save_as_mainfile(filepath=str(work/"fixture.blend"))
# Pose/object transform is not a new body/rig identity.
root.location.x=0.2
bpy.ops.wm.save_as_mainfile(filepath=str(work/"pose_only.blend"))
root.location.x=50
bpy.ops.wm.save_as_mainfile(filepath=str(work/"far_pose.blend"))
root.location.x=0.2
# Rest geometry changed intentionally to demonstrate the fingerprint warning.
body.data.vertices[0].co.x += 0.1
bpy.ops.wm.save_as_mainfile(filepath=str(work/"rebody.blend"))
"""

def run(*args):
    result = subprocess.run(["blender", "-b", *map(str,args)], text=True, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stdout + "\n" + result.stderr)
    return result.stdout

def run_report(work, conf, scene, name):
    config_path, report_path = work/f"{name}.json", work/f"{name}-report.json"
    config_path.write_text(json.dumps(conf))
    scene_sha=hashlib.sha256(scene.read_bytes()).hexdigest()
    run("--disable-autoexec", scene, "--python-exit-code", "2", "-P", HERE/"mesh_intersection_review.py",
        "--", "--config", config_path, "--output", report_path)
    assert hashlib.sha256(scene.read_bytes()).hexdigest()==scene_sha, "diagnostic changed .blend bytes"
    report = json.loads(report_path.read_text())
    assert report["mode"] == "SYNTHETIC_TEST" and report["not_visual_pass"] is True
    return report

def main():
    with tempfile.TemporaryDirectory() as temp:
        w = Path(temp)
        fixture = w/"make_fixture.py"
        fixture.write_text("import sys\nsys.path.insert(0,"+repr(str(HERE))+")\n"+FIXTURE)
        run("--factory-startup", "--disable-autoexec", "--python-exit-code","2","-P",fixture,"--",w)
        config=json.loads((w/"config.json").read_text())
        report=run_report(w,config,w/"fixture.blend","normal")
        assert not report["warnings"], report["warnings"]
        assert report["report_status"] == "REVIEW_REQUIRED"
        arch=[h for h in report["candidates"] if h["obstacle_kind"]=="architecture"]
        prop=[h for h in report["candidates"] if h["obstacle_kind"]=="small_prop"]
        assert arch and any(h["surface_overlap_pairs"]>0 for h in arch), arch
        assert all(h["disposition"]=="INTERSECTION_CANDIDATE_REVIEW" for h in arch)
        assert prop and all(h["disposition"]=="INTENTIONAL_SMALL_PROP_CANDIDATE_CHECK_SOURCE" for h in prop)
        # Intentional allowlist cannot suppress architecture collision.
        bad=copy.deepcopy(config)
        bad["intentional_prop_overlaps"].append({"actor_id":"TEST_ACTOR","actor_mesh":"TEST_Body","obstacle":"TEST_Stair",
                                                 "sample_ids":["TEST_FRAME"],"reason":"invalid shortcut",
                                                 "source_evidence":"synthetic test only"})
        bad_report=run_report(w,bad,w/"fixture.blend","bad-allow")
        assert any(x["code"]=="INVALID_INTENTIONAL_PROP_ALLOWLIST" for x in bad_report["warnings"])
        assert any(x["obstacle_kind"]=="architecture" and x["disposition"]=="INTERSECTION_CANDIDATE_REVIEW"
                   for x in bad_report["candidates"])
        pose=run_report(w,config,w/"pose_only.blend","pose")
        assert not any(x["code"]=="CAST_FINGERPRINT_CHANGED" for x in pose["warnings"])
        far=run_report(w,config,w/"far_pose.blend","far")
        assert far["report_status"]=="NO_CANDIDATES_IN_LISTED_SAMPLES" and not far["candidates"] and far["not_visual_pass"]
        rebody=run_report(w,config,w/"rebody.blend","rebody")
        assert any(x["code"]=="CAST_FINGERPRINT_CHANGED" for x in rebody["warnings"])
        swapped=copy.deepcopy(config)
        swapped["actors"][0]["id"]="TEST_CHANGED_ID"
        swapped["actors"][0]["appearance_variant"]="TEST_DIFFERENT_OUTFIT"
        swapped_report=run_report(w,swapped,w/"fixture.blend","swapped")
        assert any(x["code"]=="NATIVE_ACTOR_ID_MISMATCH" for x in swapped_report["warnings"])
        assert any(x["code"]=="CAST_FINGERPRINT_CHANGED" for x in swapped_report["warnings"])
        print("SYNTHETIC TESTS: architecture intersection; intentional grip candidate; prohibited architecture allowlist; pose-stable fingerprint; modified rest mesh; swapped actor/appearance ID. No-candidate result is not PASS; input .blend byte hashes unchanged. All checks passed. No actual source/render.")

if __name__=="__main__":
    main()
