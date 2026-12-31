"""Verify only current pre-upload derived media and actual manifest/world local bytes.
Actual server upload numeric IDs linked by independent reviewer later. No source QA.
"""
from pathlib import Path
import argparse,json,os,hashlib,sys
from fractions import Fraction
from PIL import Image
from check_remote_native import digest,sha,probe,pixel_hashes,need
from scene_matrix_recipe import SCHEMA,expect_plan,expected_world,pts_at,PIN_FIELDS,RUNTIME_FIELDS,R5D_OFFICIAL,R5D_ANCHOR_SHA,r5d_downloaded_native


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--output",required=True,type=Path);ap.add_argument("--label",required=True,choices=["LEFT","RIGHT"])
    ap.add_argument("--policy",required=True,type=Path);ap.add_argument("--authorization-basis-sha256",required=True)
    ap.add_argument("--workflow-file",required=True,type=Path);ap.add_argument("--adapter-file",required=True,type=Path);ap.add_argument("--runtime-recipe",required=True,type=Path)
    a=ap.parse_args()
    need(os.environ.get("GITHUB_ACTIONS")=="true" and os.environ.get("GITHUB_REPOSITORY")=="decadentnz03-svg/ro","actual GitHub context required")
    d=a.output;m=json.loads((d/"manifest.json").read_text());p=expect_plan(m["deterministic_plan"]);s=p["scope"]
    policy=json.loads(a.policy.read_text())
    need(sha(a.policy)==s["matrix_policy_sha256"] and sha(a.workflow_file)==s["workflow_sha256"] and
         sha(a.adapter_file)==s["adapter_sha256"] and sha(a.runtime_recipe)==s["runtime_recipe_sha256"],
         "actual workflow/adapter/policy/setup bytes differ")
    need(s["authorization_basis_sha256"]==a.authorization_basis_sha256 and
         all(s[k]==policy[k] for k in ("source_sha256","source_time_base","fps","source_first_pts","first","last","width","height","actor_ids","prior_cloud_native_sha256","shard_labels","matrix_job_name_prefix","matrix_artifact_name_prefix","required_job_steps","required_log_markers")),
         "actual root scope/approved policy mismatch")
    need(p["halo"]==policy["halo"] and p["common_anchors"]==policy["common_anchors"] and len(p["shards"])==policy["matrix_shards"],
         "actual two-shard core/halo/shared witness plan mismatch")
    sh=next(x for x in p["shards"] if x["label"]==a.label)
    need(m["schema"]==SCHEMA and m["plan_sha256"]==digest(p) and m["shard"]==sh and m["job_name"]==sh["job_name"] and m["artifact_name"]==sh["artifact_name"],
         "plan/shard identity mismatch")
    need(str(m["run_id"])==os.environ["GITHUB_RUN_ID"] and str(m["run_attempt"])==os.environ["GITHUB_RUN_ATTEMPT"] and m["head_sha"]==os.environ["GITHUB_SHA"] and "job_id" not in m and "artifact_id" not in m,
         "actual run not matched or pre-upload ID fabricated")
    need(m["provider"]=="GitHub Actions standard hosted" and m["status"]=="ACTUAL_SHARD_TECHNICAL_ONLY" and
         m["no_private_source_native_rig_artifact"] is True and m["no_cloud_pixels"] is True and m["source_media_accessed"] is False and
         m["formal_source_qa_pass"] is False and m["same_native_binary_claim"] is False and m["clean_reopen_actual"] is True,
         "invalid remote technical truth flags")
    need(all(m[k]==s[k] for k in PIN_FIELDS) and set(m["runtime"])==RUNTIME_FIELDS and
         digest(m["runtime"])==s["runtime_sha256"],"actual same-scope runtime/rig/Misc pins differ")
    allowed={"manifest.json","native-proof.json","render-lossless.mp4"}|{f"anchor-{n:07d}.png" for n in sh["extra_anchor_ordinals"]}
    need({x.name for x in d.iterdir()}==allowed and all(x.is_file() and not x.is_symlink() for x in d.iterdir()),
         "generated-only pre-upload allowlist mismatch")
    n=json.loads((d/"native-proof.json").read_text());fresh=m["fresh_native_sha256"]
    need(fresh not in policy["prior_cloud_native_sha256"] and n["fresh_native_sha256"]==fresh==n["actual_clean_reopened_native_sha256"] and n["clean_reopen_actual"] is True and sha(d/"native-proof.json")==m["native_proof_sha256"],"fresh clean actual native mismatch")
    need(n["actual_required_resources_packed_resolved"] is True and all(n[k]==s[k] for k in ("original_rig_sha256","original_misc_sha256","static_world_sha256","adapter_sha256","world_exporter_sha256")),"actual rig/Misc/static world/dependency proof differs")
    need(n['actual_full_native_clean_reopen_world_count']==102 and n['actual_all16_original_rig_fingerprint_equal'] is True and
         len(n['actual_dependency_audit_sha256'])==64 and
         len(s['actual_full_normalized_current_world_sha256'])==64 and n['actual_full_native_clean_reopen_world_digest']==s['actual_full_normalized_current_world_sha256'],
         'actual all102 normalized current native digest/persistence not bound to shared plan')
    checks=n['actual_approved_current_source_numeric_anchor_checks']
    need([x['ordinal'] for x in checks]==p['common_anchors'] and all(x['approved_source_numeric_comparison_within_tolerance'] is True and len(x['actual_numeric_subset_sha256'])==64 and len(x['expected_approved_numeric_subset_sha256'])==64 for x in checks),
         'approved source numeric common anchor actual comparisons absent')
    lo,hi=sh["render"];ords=list(range(lo,hi+1));extra=sh["extra_anchor_ordinals"];video=d/"render-lossless.mp4" 
    q=probe(video);expected=[(pts_at(p,x)-pts_at(p,lo))*Fraction(s["source_time_base"]) for x in ords]
    need(sha(video)==m["lossless_sha256"] and q["silent"] and q["size"]==(540,960) and q["elapsed"]==expected,
         "actual shard lossless PNG-derived video clock/size/audio/hash differs")
    rgb=pixel_hashes(video);rows=m["frames"];world=n["rows"]
    need(len(rgb)==len(ords) and n["actual_evaluated_world_row_count"]==len(ords)+len(extra) and
         [x["ordinal"] for x in rows]==[x["ordinal"] for x in world]==ords+extra,"actual shard coverage mismatch")
    for i,(row,w) in enumerate(zip(rows,world)):
        ordinal=row["ordinal"]
        need(row["source_pts"]==w["source_pts"]==pts_at(p,ordinal) and row["fresh_native_sha256"]==w["fresh_native_sha256"]==fresh and row["world_sha256"]==w["world_sha256"]==expected_world(w["evaluated_world"],s),"current actual native/world/PTS mismatch")
        if ordinal in extra:
            png=d/f"anchor-{ordinal:07d}.png";need(sha(png)==row["png_sha256"],"actual generated shared anchor byte mismatch")
            with Image.open(png) as im:
                need(im.format=="PNG" and im.mode=="RGB" and im.size==(540,960),"generated anchor format differs")
                h=hashlib.sha256(im.tobytes()).hexdigest()
        else:h=rgb[i]
        need(h==row["rgb_sha256"],"actual decoded RGB differs from current shard proof")
    approved_file=Path(__file__).resolve().parent.parent/'matrix-approved-cloud-numeric-anchors.json'
    need(sha(approved_file)==R5D_OFFICIAL['approved_cloud_numeric_anchor_manifest_sha256'],"exact approved numeric anchor file differs")
    approved={a['ordinal']:a for a in json.loads(approved_file.read_text())['anchors']}
    need({str(k):digest(v) for k,v in approved.items()}==R5D_ANCHOR_SHA,"approved numeric subhash mismatch")
    r5d_downloaded_native(n,s,approved)
    print("ACTUAL R5D MATRIX SHARD DERIVED MEDIA VERIFIED",a.label,fresh,m["plan_sha256"],len(rows),flush=True)
if __name__=="__main__":main()
