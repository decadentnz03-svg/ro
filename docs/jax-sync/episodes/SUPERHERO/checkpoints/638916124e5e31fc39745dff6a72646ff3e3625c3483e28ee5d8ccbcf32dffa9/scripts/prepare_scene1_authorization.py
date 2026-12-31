"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Gate-bound pending recovery scope. Refuses to proceed without actual dual global approval."""
import pathlib,json,hashlib,sys
E=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
P=E/'SUPERHERO-recovery-scene-ledger.json';l=json.loads(P.read_text());scene=l['scenes'][0]
assert not scene['v1_attempts'],'Never replace actual attempt history'
gate=g.SceneGate(l,E)
gate.preflight();print('CURRENT GLOBAL PREFLIGHT CHECKS PASS',flush=True)
prereq=gate.prerequisites('V1',scene['id']);sb=g.basis(g.scene_spec_record(l,scene))
scope=E/'source-spec/SCENE001-recovery-scope-planned.json'
ref=dict(path=str(scope.relative_to(E)),sha256=hashlib.sha256(scope.read_bytes()).hexdigest())
doc=dict(prerequisites=prereq,scene_spec_basis_sha256=sb,scene_id=scene['id'],scene_first=scene['first'],scene_last=scene['last'],shot_ids=scene['shot_ids'])
(E/'preflight/current-scene1-prerequisites.json').write_text(json.dumps(doc,indent=2)+'\n')
auth=dict(episode=l['episode'],scene_id=scene['id'],scene_first=0,scene_last=101,shot_ids=scene['shot_ids'],version='V1',attempt_index=1,produced_by=l['authority']['producer'],mode='BUILD',prior_receipt_sha256=None,prerequisites=prereq,scope_reason='Fresh whole-scene native recovery after storage loss, actual R3 dual-signed cast and exact source original current f0–101 six angles. Rebuild all source causal action/piano/cash/contacts; no old native scene or receipt retained, historical actual visual proof only. All source camera/boundaries and original Misc/native rig locked; live source palette and physical shadow. No scene2, no old authorization or per-angle pass.',scope_evidence=ref,retained_from=None,qa5_review=None,review=None,scene_index=0,scene_spec_basis_sha256=sb)
scene['v1_attempts']=[dict(authorization=auth,attempt_started_utc=None,voided_utc=None,void_reason=None,receipt=None)]
P.write_text(json.dumps(l,ensure_ascii=False,indent=2)+'\n')
import jsonschema
jsonschema.Draft202012Validator(json.loads((E/'qa-scene-v2/scene_ledger.schema.json').read_text())).validate(l)
print('PENDING ACTUAL SCOPE, NO START',g.basis(auth),'ledger',hashlib.sha256(P.read_bytes()).hexdigest(),'scene spec',sb,flush=True)
