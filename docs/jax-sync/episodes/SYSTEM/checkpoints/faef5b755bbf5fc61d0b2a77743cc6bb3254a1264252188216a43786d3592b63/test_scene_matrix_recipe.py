"""Only synthetic color-frame fixtures and simulated observations; no real GH job."""
import hashlib,json,subprocess,tempfile,unittest,zipfile
from pathlib import Path
from PIL import Image
from check_remote_native import Blocked,digest,sha,pixel_hashes,probe
from scene_matrix_recipe import SCHEMA,plan,pts_at,verify_stitch

S=lambda n:f"{n:064x}"
MAT=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]
RUNTIME={"blender_archive_sha256":S(9),"blender_version":"synthetic-test",
         "host_image":"synthetic","mesa_renderer":"synthetic","cpu_arch":"synthetic","threads":2,
         "engine":"synthetic","samples":2,"driver_sha256":S(10),"dependency_manifest_sha256":S(11),"pixel_format":"rgb24","cpu_model_and_flags_sha256":S(13)}


class Fixture(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.r=Path(t.name)
        self.s={"first":10,"last":25,"source_first_pts":5000,"source_time_base":"1/1000","fps":"2",
                "width":8,"height":8,"actor_ids":["Synthetic"],"prior_cloud_native_sha256":[S(300)],"source_sha256":S(1),"recipe_sha256":S(2),
                "input_manifest_sha256":S(3),"runtime_sha256":digest(RUNTIME),
                "original_rig_sha256":S(5),"original_misc_sha256":S(6),"static_world_sha256":S(7),
                "adapter_sha256":S(40),"world_exporter_sha256":S(41),"matrix_policy_sha256":S(43),"runtime_recipe_sha256":S(44),
                "shard_labels":["LEFT","RIGHT"],"matrix_job_name_prefix":"synthetic shard","matrix_artifact_name_prefix":"synthetic-matrix",
                "required_job_steps":["build","reopen","render","verify"],
                "required_log_markers":["synthetic build done","synthetic native reopen done","synthetic render done"]}
        wf=self.r/"workflow.txt";wf.write_text("synthetic workflow only");self.s["workflow_sha256"]=sha(wf)
        log=self.r/"job.log";log.write_text("\n".join(self.s["required_log_markers"]))
        auth=self.r/"scope-auth.json";auth.write_text(json.dumps({"role":"root","actual_matrix_scope_authorized":True,
            "authorized_utc":"2020-01-01T00:00:00Z",**{k:self.s[k] for k in ("source_sha256","recipe_sha256","first","last","workflow_sha256","adapter_sha256","matrix_policy_sha256","runtime_recipe_sha256")}}))
        self.s["authorization_basis_sha256"]=sha(auth)
        self.p=plan(self.s,2,3,[10,25]);self.pack={"plan_sha256":digest(self.p),"shards":[],"actual_scope_authorization":{"path":auth.name,"sha256":sha(auth)}}
        for j in range(2):self.pack["shards"].append(self.artifact(j))
    def world(self,n):
        v={"native_rig_verified":True,"misc_id":1,"misc_pixel_sha256":S(5),"root_world_xyz":[0,0,0],"root_world_matrix":MAT,"native_joint_world":{"root":MAT}}
        for side in ("left","right"):
            v[side+"_hand"]={"distal_endpoint_world_xyz":[0,0,0],"contact_state":"synthetic","prop_id":None,"owner":None,"attachment_parent":None}
            v[side+"_foot"]={"evaluated_sole_xyz":[0,0,0],"world_xy":[0,0],"surface_z":0,"sole_gap_z":0,
                "phase":"PLANTED","plant_reference_world_xy":[0,0],"planted_drift_xy":[0,0]}
        return {"camera":{"world_matrix":MAT,"lens_mm":24,"x":n},"actors":{"Synthetic":v},
            "props":{"synthetic":{"world_matrix":MAT,"owner":None,"attachment_parent":None,"contact_state":"none"}},
            "lighting":{"global_shadows":True,"lights":{"synthetic":{"world_matrix":MAT,"energy":1,"color":[1,1,1]}},"material_state_sha256":S(42)},
            "physical_state":{"unintended_collision_count":0,"source_intentional_contact_exceptions":[],"actual_contact_witness":{"test_only":n}}}
    def artifact(self,j,alter_rgb=None,alter_world=None,wrong_run=False,runtime=False,old_cloud=False,not_reopened=False):
        sh=self.p["shards"][j];folder=self.r/f"build{j}-{len(list(self.r.glob('build*')))}";folder.mkdir()
        a,b=sh["render"];ords=list(range(a,b+1));extra=sh["extra_anchor_ordinals"];native=S(300) if old_cloud else S(100+j)
        rows=[];wrows=[]
        for i,n in enumerate(ords+extra):
            rgb=(n*4%255,30,90) if n!=alter_rgb else (200,20,77)
            im=Image.new("RGB",(8,8),rgb)
            h=hashlib.sha256(im.tobytes()).hexdigest()
            world=self.world(n)
            if n==alter_world:world["camera"]["x"]+=1
            wh=digest(world)
            row={"ordinal":n,"source_pts":pts_at(self.p,n),"fresh_native_sha256":native,"rgb_sha256":h,"world_sha256":wh}
            if n in extra:
                p=folder/f"anchor-{n:07d}.png";im.save(p);row["png_sha256"]=sha(p)
            else:im.save(folder/f"f{i:04d}.png")
            rows.append(row)
            wrows.append({"ordinal":n,"source_pts":pts_at(self.p,n),"fresh_native_sha256":native,"evaluated_world":world,"world_sha256":wh})
        vid=folder/"render-lossless.mp4"
        subprocess.run(["ffmpeg","-v","error","-framerate","2","-i",str(folder/"f%04d.png"),"-an","-threads","1",
                        "-c:v","libx264rgb","-crf","0","-pix_fmt","rgb24","-video_track_timescale","1000",str(vid)],check=True,capture_output=True)
        nw={"fresh_native_sha256":native,"actual_clean_reopened_native_sha256":S(999) if not_reopened else native,
            "clean_reopen_actual":True,"actual_required_resources_packed_resolved":True,"actual_dependency_audit_sha256":S(12),
            "actual_evaluated_world_row_count":len(wrows),**{k:self.s[k] for k in ("original_rig_sha256","original_misc_sha256","static_world_sha256","adapter_sha256","world_exporter_sha256")},"rows":wrows}
        (folder/"native-proof.json").write_text(json.dumps(nw))
        m={"schema":SCHEMA,"provider":"GitHub Actions standard hosted","status":"ACTUAL_SHARD_TECHNICAL_ONLY",
           "plan_sha256":digest(self.p),"shard":sh,"no_private_source_native_rig_artifact":True,"formal_source_qa_pass":False,"no_cloud_pixels":True,"source_media_accessed":False,
           **{k:v for k,v in self.s.items() if k.endswith("_sha256") and k!="prior_cloud_native_sha256"},"runtime":dict(RUNTIME),"fresh_native_sha256":native,
           "clean_reopen_actual":True,"same_native_binary_claim":False,"run_id":10 if not wrong_run else 11,"run_attempt":1,
           "job_name":sh["job_name"],"artifact_name":sh["artifact_name"],"head_sha":"a"*40,"native_proof_sha256":sha(folder/"native-proof.json"),
           "lossless_sha256":sha(vid),"frames":rows}
        if runtime:m["runtime"]["mesa_renderer"]="unqualified"
        (folder/"manifest.json").write_text(json.dumps(m))
        z=folder.with_suffix(".zip")
        with zipfile.ZipFile(z,"w",compression=zipfile.ZIP_DEFLATED) as f:
            for name in ["manifest.json","native-proof.json","render-lossless.mp4",*(f"anchor-{n:07d}.png" for n in extra)]:
                f.write(folder/name,name)
        log=folder.with_suffix(".job.log")
        log.write_text("\n".join(self.s["required_log_markers"])+f"\nSHA256 digest of uploaded artifact zip is {sha(z)}\nArtifact {sh['artifact_name']} has been successfully uploaded! Final size is {z.stat().st_size} bytes. Artifact ID is {200+j}\n")
        obs={"method":"independent actual authorized GitHub connector read","status":"completed","conclusion":"success","all_required_actual_steps_verified":True,"actual_pinned_input_runtime_native_receipt_reviewed":True,
             "artifact_sha256":sha(z),"artifact_bytes":z.stat().st_size,"run_created_utc":"2020-01-01T00:00:01Z","observed_utc":"2020-01-01T00:00:02Z",
             "actual_workflow_file":{"path":"workflow.txt","sha256":sha(self.r/"workflow.txt")},
             "actual_job_log":{"path":log.name,"sha256":sha(log)},
             "actual_job_steps":[{"name":k,"status":"completed","conclusion":"success"} for k in self.s["required_job_steps"]],
             "job_id":100+j,"artifact_id":200+j,**{k:m[k] for k in ("run_id","run_attempt","head_sha","job_name","artifact_name")}}
        o=folder.with_suffix(".observation.json");o.write_text(json.dumps(obs))
        return {"shard_id":j,"archive":{"path":z.name,"sha256":sha(z)},"live_observation_receipt":{"path":o.name,"sha256":sha(o)}}
    def verify(self):
        f=self.r/"merge-work";f.mkdir()
        return verify_stitch(self.p,self.pack,self.r,f,self.r/"output.mp4")
    def test_actual_lossless_synthetic_cfr_stitch(self):
        q=self.verify();self.assertEqual(q["frame_count"],16);self.assertFalse(q["same_native_binary_claim"])
        self.assertTrue(q["actual_source_visual_qa_pending"])
        self.assertEqual(pixel_hashes(self.r/"output.mp4"),q["actual_decoded_core_rgb_sha256"])
        self.assertEqual(q["actual_pts"],list(range(5000,5000+16*500,500)))
        self.assertEqual([x["core"] for x in q["actual_core_provenance"]],[[10,17],[18,25]])
    def test_overlap_rgb_mismatch_rejected(self):
        self.pack["shards"][1]=self.artifact(1,alter_rgb=17)
        with self.assertRaisesRegex(Blocked,"overlapping actual decoded RGB/world mismatch"):self.verify()
        self.assertFalse((self.r/"output.mp4").exists())
    def test_overlap_world_mismatch_rejected(self):
        self.pack["shards"][1]=self.artifact(1,alter_world=18)
        with self.assertRaisesRegex(Blocked,"overlapping actual decoded RGB/world mismatch"):self.verify()
    def test_common_anchor_mismatch_rejected(self):
        self.pack["shards"][1]=self.artifact(1,alter_rgb=10)
        with self.assertRaisesRegex(Blocked,"overlapping actual decoded RGB/world mismatch"):self.verify()
    def test_different_run_rejected(self):
        self.pack["shards"][1]=self.artifact(1,wrong_run=True)
        with self.assertRaisesRegex(Blocked,"one exact current matrix run"):self.verify()
    def test_runtime_mismatch_rejected(self):
        self.pack["shards"][1]=self.artifact(1,runtime=True)
        with self.assertRaisesRegex(Blocked,"runtime fingerprint differs"):self.verify()
    def test_old_cloud_native_rejected(self):
        self.pack["shards"][1]=self.artifact(1,old_cloud=True)
        with self.assertRaisesRegex(Blocked,"prior cloud native reused"):self.verify()
    def test_wrong_clean_reopen_native_rejected(self):
        self.pack["shards"][1]=self.artifact(1,not_reopened=True)
        with self.assertRaisesRegex(Blocked,"same-shard native proof mismatch"):self.verify()
    def test_missing_shard_rejected(self):
        self.pack["shards"].pop()
        with self.assertRaisesRegex(Blocked,"missing, duplicate"):self.verify()
    def test_forged_server_digest_rejected(self):
        ref=self.pack["shards"][0]["live_observation_receipt"];o=self.r/ref["path"];j=json.loads(o.read_text())
        j["artifact_sha256"]=S(22);o.write_text(json.dumps(j));ref["sha256"]=sha(o)
        with self.assertRaisesRegex(Blocked,"server artifact digest"):self.verify()
    def test_wrong_live_observation_job_marker_rejected(self):
        ref=self.pack["shards"][0]["live_observation_receipt"];o=self.r/ref["path"];j=json.loads(o.read_text())
        j["actual_job_steps"]=j["actual_job_steps"][:-1];o.write_text(json.dumps(j));ref["sha256"]=sha(o)
        with self.assertRaisesRegex(Blocked,"actual pinned job step"):self.verify()
    def test_scope_authorization_stale_rejected(self):
        ref=self.pack["actual_scope_authorization"];o=self.r/ref["path"];j=json.loads(o.read_text())
        j["actual_matrix_scope_authorized"]=False;o.write_text(json.dumps(j));ref["sha256"]=sha(o)
        with self.assertRaisesRegex(Blocked,"exact independently approved"):self.verify()
    def test_unbound_artifact_numeric_id_rejected(self):
        ref=self.pack["shards"][0]["live_observation_receipt"];o=self.r/ref["path"];j=json.loads(o.read_text())
        j["artifact_id"]=999;o.write_text(json.dumps(j));ref["sha256"]=sha(o)
        with self.assertRaisesRegex(Blocked,"upload log does not bind"):self.verify()
    def test_plan_source_clock_incompatible_rejected(self):
        s=dict(self.s);s["source_time_base"]="1/1001"
        with self.assertRaisesRegex(Blocked,"exact rational CFR"):plan(s,2,3,[10,25])
    def test_changed_core_plan_rejected(self):
        self.p["shards"][0]["core"][1]-=1
        with self.assertRaisesRegex(Blocked,"not exact deterministic partition"):self.verify()

if __name__=="__main__":
    unittest.main()
