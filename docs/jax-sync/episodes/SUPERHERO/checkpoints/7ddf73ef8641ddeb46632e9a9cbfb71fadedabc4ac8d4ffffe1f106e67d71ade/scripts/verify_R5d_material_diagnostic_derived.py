"""Pre-upload verify exactly two hash/metadata JSON files; no rendered frames."""
import argparse,json,os
from pathlib import Path
from check_remote_native import sha,digest,need
from scene_matrix_recipe import R5D_OFFICIAL,R5D_ANCHOR_SHA,r5d_numeric_from_world,close_numeric
from compare_R5d_material_diagnostic import validate_diagnostic
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--docs',type=Path,required=True);ap.add_argument('--workflow',type=Path,required=True);ap.add_argument('--label',choices=['LEFT','RIGHT'],required=True);ap.add_argument('--auth-hash',required=True);a=ap.parse_args()
    d=a.output;need({v.name for v in d.iterdir()}=={'actual-material-diagnostic.json','actual-material-diagnostic-receipt.json'} and all(v.is_file() and not v.is_symlink() for v in d.iterdir()),'no-render diagnostic artifact allowlist')
    n=json.loads((d/'actual-material-diagnostic.json').read_text());r=json.loads((d/'actual-material-diagnostic-receipt.json').read_text())
    validate_diagnostic(n)
    need(r['status']=='ACTUAL_FRESH_HOSTED_MATERIAL_DIAGNOSTIC_ONLY_NO_RENDER_NO_STITCH_NO_APPROVAL' and r['diagnostic_label']==a.label and r['actual_authorization_basis_sha256']==a.auth_hash and r['actual_workflow_sha256']==sha(a.workflow) and
        r['actual_recipe_manifest_sha256']==sha(a.docs/'manifest.json') and r['actual_adapter_sha256']==sha(a.docs/'scripts/github_runner_scene001_R5d_material_diagnostic.py') and
        r['actual_policy_sha256']==sha(a.docs/'SH-R5d-matrix-policy.json') and r['actual_runtime_recipe_sha256']==sha(a.docs/'SH-R5d-matrix-runtime-setup.txt'),'actual exact authorization/workflow/recipe mismatch')
    need(r['actual_github']['GITHUB_RUN_ID']==os.environ['GITHUB_RUN_ID'] and r['actual_github']['GITHUB_SHA']==os.environ['GITHUB_SHA'] and r['actual_github']['GITHUB_RUN_ATTEMPT']==os.environ['GITHUB_RUN_ATTEMPT'] and os.environ['GITHUB_ACTIONS']=='true', 'actual live current runner identity differs')
    need(r['actual_material_diagnostic_sha256']==sha(d/'actual-material-diagnostic.json') and r['actual_fresh_native_sha256']==n['fresh_native_sha256'] and r['actual_original_rig_sha256']==n['original_rig_sha256'] and r['actual_original_misc_sha256']==n['original_misc_sha256'] and r['actual_legacy_static_world_sha256']==n['legacy_static_world_sha256'],
         'actual clean native diagnostic identity differs')
    need(r['actual_render_call_count']==0 and r['actual_source_media_accessed'] is False and r['actual_source_qa_pass'] is False and r['no_raw_pixels_native_or_rig_artifact'] is True,
         'diagnostic truth flags differ')
    need(r['actual_public_input_proof_sha256']==digest(r['actual_public_input_proof']) and r['actual_no_render_runtime_sha256']==digest(r['actual_no_render_runtime']) and r['actual_no_render_runtime']['no_render_GPU_driver_not_measured'] is True,
         'actual input/runtime observation differs')
    p=a.docs/'matrix-approved-cloud-numeric-anchors.json';need(sha(p)==R5D_OFFICIAL['approved_cloud_numeric_anchor_manifest_sha256'],'exact approved anchor metadata differs')
    approved={e['ordinal']:e for e in json.loads(p.read_text())['anchors']};states={e['ordinal']:e for e in n['actual_material_states']}
    checks=r['actual_approved_source_numeric_anchor_checks'];need([x['ordinal'] for x in checks]==[77,90,93],'actual 3 numeric checks absent')
    for e in checks:
        i=e['ordinal'];v=r5d_numeric_from_world(states[i]['actual_normalized_world_row'],approved[i])
        need(digest(approved[i])==R5D_ANCHOR_SHA[str(i)]==e['expected_approved_numeric_subset_sha256'] and digest(v)==e['actual_numeric_subset_sha256'] and close_numeric(v,approved[i],.005) and e['actual_numeric_compatibility'] is True,'actual approved anchor numeric proof differs')
    print('ACTUAL HOSTED R5D MATERIAL DIAGNOSTIC ONLY JSON VERIFIED',a.label,n['fresh_native_sha256'],sha(d/'actual-material-diagnostic.json'),flush=True)
if __name__=='__main__':main()
