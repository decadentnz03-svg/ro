"""Synthetic metadata/byte tests only; no source or actual reviewer claims."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import pr_scene2_remote_predecessor as b

class BridgeTests(unittest.TestCase):
 def setUp(self):
  self.l={"episode":b.EPISODE,"source":{"video":{"sha256":b.SOURCE}},"scenes":[{"id":"SCENE01","first":0,"last":129,"v1":None},{"id":"SCENE02","first":130,"last":274,"lead_in":{"first":86,"last":129},"payoff":{"first":275,"last":318}}]}
  self.bridge={"schema":"jax-pr-scene2-remote-predecessor/1","episode":b.EPISODE,"version":"V1","scene_id":"SCENE02","editable_base_use":"DISTINCT_PRIVATE_CAST_ENVIRONMENT_BASE_ONLY","same_native_binary_claim":False,"local_predecessor_scene_complete":False,"remote_master_only_predecessor":True}

 def test_specific_scope_no_local_impersonation(self):
  b.check_current_scope(self.l,self.bridge)
  bad=copy.deepcopy(self.bridge);bad["same_native_binary_claim"]=True
  with self.assertRaisesRegex(ValueError,"distinct"):b.check_current_scope(self.l,bad)
  bad=copy.deepcopy(self.l);bad["scenes"][0]["v1"]={"status":"PASS"}
  with self.assertRaisesRegex(ValueError,"fabricated local"):b.check_current_scope(bad,self.bridge)
  bad=copy.deepcopy(self.l);bad["scenes"][1]["lead_in"]["first"]=125
  with self.assertRaisesRegex(ValueError,"partition changed"):b.check_current_scope(bad,self.bridge)

 def test_actual_prior_review_shape_wrong_basis_identity(self):
  a={"producer":"p","qa5":"q","root":"r"}
  p={"producer_id":"p","reviewer_ids":{"qa5":"q","root":"r"},"scope":{"episode":"PRINCIPAL","scene_id":"SCENE01","version":"V1","first":0,"last":129,"source_sha256":b.SOURCE,"source_time_base":"1/15360"},"remote":{"run_id":52878194283,"artifact_id":18296450974,"artifact":{"sha256":b.REMOTE_ARTIFACT},"fresh_native_sha256":b.REMOTE_NATIVE,"artifact_protocol":"principal-r5d-full/1"}}
  basis=b.digest(p)
  p["reviews"]=[{"role":role,"reviewer_id":a[role],"decision":"PASS","evidence_basis_sha256":basis,"fresh_native_sha256":b.REMOTE_NATIVE,"actual_normal_slow_and_chronology_review":True,"actual_context_chronology_review":True,"actual_preview_review":True,"open_issues":[],"reviewed_utc":utc} for role,utc in (("qa5","2020-01-01T00:00:00Z"),("root","2020-01-01T00:00:01Z"))]
  r={"status":"OFFICIAL_REMOTE_ACTUAL_DUAL_INDEPENDENT_SOURCE_SCENE_PASS","actual_final_checker_exit":0,"actual_final_checker_status":"REMOTE_EVIDENCE_AND_DUAL_REVIEW_STRUCTURE_PASS","actual_checker_sha256":b.REMOTE_CHECKER,"actual_checker_protocol":"principal-r5d-full/1","actual_formal_evidence_basis_sha256":basis,"actual_dual_signed_packet_sha256":b.PACKET,"actual_remote_fresh_native_sha256":b.REMOTE_NATIVE,"actual_remote_artifact_sha256":b.REMOTE_ARTIFACT,"source_sha256":b.SOURCE,"source_first":0,"source_last":129,"actual_remote_full_native_frame_count":130,"separate_cloud_actual_R5d_native_sha256":b.CLOUD_NATIVE,"separate_cloud_actual_65_frames_natural_boundary_stop":True,"separate_cloud_is_not_complete_or_mixed":True}
  with patch.object(b,"REMOTE_BASIS",basis):
   snapshot,_=b.check_release_identity(r,p,a);self.assertEqual(snapshot["record_id"],b.REMOTE_ID);self.assertEqual(snapshot["basis_sha256"],basis)
   bad=copy.deepcopy(p);bad["reviews"][0]["evidence_basis_sha256"]="f"*64
   with self.assertRaisesRegex(ValueError,"approved remote review"):b.check_release_identity(r,bad,a)
   bad=copy.deepcopy(p);bad["reviews"][0]["reviewer_id"]="p"
   with self.assertRaisesRegex(ValueError,"approved remote review"):b.check_release_identity(r,bad,a)
   bad=copy.deepcopy(r);bad["actual_remote_fresh_native_sha256"]=b.CLOUD_NATIVE
   with self.assertRaisesRegex(ValueError,"official predecessor"):b.check_release_identity(bad,p,a)

 def test_current_scope_bridge_ref_required(self):
  ref={"path":"bridge.json","sha256":"a"*64};b.verify_current_scope_link({"remote_predecessor_bridge":ref},ref)
  with self.assertRaisesRegex(ValueError,"does not bind"):b.verify_current_scope_link({},ref)
  with self.assertRaisesRegex(ValueError,"does not bind"):b.verify_current_scope_link({"remote_predecessor_bridge":{"path":"bridge.json","sha256":"f"*64}},ref)

 def test_boundary_exact_bases_and_no_mixing(self):
  native="a"*64;basis="b"*64
  cut={"left_scene":"SCENE01","right_scene":"SCENE02","left_shot":"P02","right_shot":"P03","version":"V1","left_scene_basis_sha256":b.REMOTE_BASIS,"right_scene_basis_sha256":basis,"before":list(range(125,130)),"after":list(range(130,135))}
  proof={"provider_lineage":{"left_provider":"ACTUAL_OFFICIAL_GITHUB_REMOTE_R5D","left_remote_native_sha256":b.REMOTE_NATIVE,"left_remote_master_sha256":b.REMOTE_MASTER,"right_provider":"ACTUAL_CURRENT_LOCAL_SCENE02","right_current_native_sha256":native,"mixed_prior_pixels":False}}
  b.boundary_identity(cut,proof,basis,native)
  bad=copy.deepcopy(cut);bad["left_scene_basis_sha256"]="0"*64
  with self.assertRaisesRegex(ValueError,"exact remote prior"):b.boundary_identity(bad,proof,basis,native)
  bad=copy.deepcopy(cut);bad["right_shot"]="P04"
  with self.assertRaisesRegex(ValueError,"exact remote prior"):b.boundary_identity(bad,proof,basis,native)
  bad=copy.deepcopy(proof);bad["provider_lineage"]["mixed_prior_pixels"]=True
  with self.assertRaisesRegex(ValueError,"lineage wrong"):b.boundary_identity(cut,bad,basis,native)
  bad=copy.deepcopy(proof);bad["provider_lineage"]["right_current_native_sha256"]=b.CLOUD_NATIVE
  with self.assertRaisesRegex(ValueError,"impersonation"):b.boundary_identity(cut,bad,basis,b.CLOUD_NATIVE)

 def test_current_local_lineage_no_prior_pixels_or_wrong_clock(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);native=root/"synthetic.blend";native.write_text("SYNTHETIC ONLY")
   log=root/"synthetic.log";log.write_text("\n".join(f"Saved: f{i}.png (SYNTHETIC)" for i in range(130,275)))
   ref=lambda p:{"path":p.name,"sha256":b.sha(p)};nr=ref(native)["sha256"];rows=[];expected=[];raws=[]
   for i in range(130,275):
    f=root/f"f{i}.png";f.write_text(f"synthetic non-image {i}")
    render=ref(f);rgb=render["sha256"]
    expected.append({"ordinal":i,"source_pts":i*256,"render":render})
    raws.append({"ordinal":i,"source_pts":i*256,"actual_raw_frame":render,"actual_raw_decoded_rgb_sha256":rgb,"native_scene_sha256":nr})
    rows.append({"ordinal":i,"source_pts":i*256,"render_sha256":rgb,"decoded_rgb_sha256":rgb,"native_scene_sha256":nr,"raw_frame_sha256":render["sha256"]})
   receipt=root/"synthetic-chunk.json";chunk={"status":"ACTUAL_CURRENT_LOCAL_SCENE02_NATIVE_CHUNK","scene_id":"SCENE02","version":"V1","provider":"ACTUAL_CURRENT_LOCAL_SCENE02","native_scene_sha256":nr,"actual_render_log":ref(log),"rows":raws};receipt.write_text(json.dumps(chunk))
   for row in rows:row["actual_render_receipt_sha256"]=ref(receipt)["sha256"]
   q=root/"lineage.json";j={"scene_id":"SCENE02","version":"V1","provider":"ACTUAL_CURRENT_LOCAL_SCENE02","native_scene_sha256":nr,"mixed_prior_pixels":False,"actual_render_receipts":[ref(receipt)],"rows":rows};q.write_text(json.dumps(j))
   class Stub:
    def __init__(self):self.root=root;self.scene_rows={("V1","SCENE02"):expected}
    def file(self,x):return b.file_ref(root,x)
    def image(self,x):return x["sha256"]
   g=Stub();proof={"actual_local_frame_lineage":ref(q)};current={"native_scene":ref(native)}
   b.validate_local_lineage(g,current,proof,{"remote_pixels":set(),"excluded_cloud_pixels":set()})
   for prior in ({"remote_pixels":{rows[0]["decoded_rgb_sha256"]},"excluded_cloud_pixels":set()},{"remote_pixels":set(),"excluded_cloud_pixels":{rows[0]["decoded_rgb_sha256"]}}):
    with self.assertRaisesRegex(ValueError,"prior provider pixel reused"):b.validate_local_lineage(g,current,proof,prior)
   j["rows"][0]["source_pts"]+=1;q.write_text(json.dumps(j));proof["actual_local_frame_lineage"]=ref(q)
   with self.assertRaisesRegex(ValueError,"lineage differs"):b.validate_local_lineage(g,current,proof,{"remote_pixels":set(),"excluded_cloud_pixels":set()})
   j["rows"][0]["source_pts"]-=1
   chunk["native_scene_sha256"]=b.CLOUD_NATIVE;receipt.write_text(json.dumps(chunk));j["actual_render_receipts"]=[ref(receipt)];q.write_text(json.dumps(j));proof["actual_local_frame_lineage"]=ref(q)
   with self.assertRaisesRegex(ValueError,"receipt missing/stale"):b.validate_local_lineage(g,current,proof,{"remote_pixels":set(),"excluded_cloud_pixels":set()})
   chunk["native_scene_sha256"]=nr;chunk["rows"]=raws[:-1];receipt.write_text(json.dumps(chunk));j["actual_render_receipts"]=[ref(receipt)];q.write_text(json.dumps(j));proof["actual_local_frame_lineage"]=ref(q)
   with self.assertRaisesRegex(ValueError,"cover exact145"):b.validate_local_lineage(g,current,proof,{"remote_pixels":set(),"excluded_cloud_pixels":set()})
   chunk["rows"]=raws;chunk["rows"][0]["source_pts"]+=1;receipt.write_text(json.dumps(chunk));j["actual_render_receipts"]=[ref(receipt)];q.write_text(json.dumps(j));proof["actual_local_frame_lineage"]=ref(q)
   with self.assertRaisesRegex(ValueError,"chunk raw/native/ordinal"):b.validate_local_lineage(g,current,proof,{"remote_pixels":set(),"excluded_cloud_pixels":set()})

 def test_file_ref_wrong_path_hash(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);p=root/"synthetic.json";p.write_text("{}");ref={"path":p.name,"sha256":b.sha(p)}
   self.assertEqual(b.file_ref(root,ref),p)
   with self.assertRaisesRegex(ValueError,"bytes differ"):b.file_ref(root,ref,"e"*64)
   with self.assertRaisesRegex(ValueError,"regular ledger-contained"):b.file_ref(root,{"path":"../synthetic.json","sha256":ref["sha256"]})

if __name__=="__main__":unittest.main()
