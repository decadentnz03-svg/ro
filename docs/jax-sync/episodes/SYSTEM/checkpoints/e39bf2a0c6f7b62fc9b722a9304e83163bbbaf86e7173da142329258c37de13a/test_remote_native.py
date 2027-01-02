"""Synthetic tests ONLY: generated color tiles and simulated connector JSON.
They exercise byte/media/basis checks, never attest any real GitHub run or art.
"""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile
from PIL import Image
from check_remote_native import PR_R5D_PROTOCOL,PR_R5D_PREFIX,PR_R5D_HEAD,PR_R5D_MANIFEST_SHA,PR_R5D_WORKFLOW,PR_R5D_WORKFLOW_SHA,PR_R5D_FILES,PR_R5D_REL,PR_R5D_SOURCE_SHA,PR_R5D_CLOUD,check_pr_r5d_contract,scope_fields,Blocked,PROTOCOLS,PHASE_FIELDS,principal_tech,contract_basis,check_source_context,canon,digest,file_ref,full_private,git_blob,live_observation,pixel_hashes,probe,sha,tech,unpack_artifact

TIMES=("2020-01-01T00:00:00Z","2020-01-01T00:00:01Z","2020-01-01T00:00:02Z","2020-01-01T00:00:03Z")
NATIVE="1"*64
CLOUD="2"*64
ASSET="3"*64
COMMIT="a"*40
UPSTREAM="b"*40
MAT=[[float(i==j) for j in range(4)] for i in range(4)]


class Fixture(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.r=Path(t.name)
        for d in ("src","ren","pair","wrong","release"):(self.r/d).mkdir()
        for i in range(2):
            src=Image.new("RGB",(8,8),(15+i,40,80));ren=Image.new("RGB",(8,8),(90,i+30,10))
            pair=Image.new("RGB",(16,8));pair.paste(src,(0,0));pair.paste(ren,(8,0))
            for n,im in (("src",src),("ren",ren),("pair",pair),("wrong",Image.new("RGB",(16,8),(0,255,i)))):
                im.save(self.r/n/f"f{i}.png")
        for folder,target,rate in (("src","original.mp4",2),("ren","master.mp4",2),("ren","preview.mp4",2),
                                   ("pair","normal.mp4",2),("pair","slow.mp4",1),("wrong","wrong.mp4",2)):
            subprocess.run(["ffmpeg","-v","error","-threads","1","-framerate",str(rate),"-i",str(self.r/folder/"f%d.png"),
                            "-frames:v","2","-an","-c:v","libx264rgb","-crf","0","-threads","1","-pix_fmt","rgb24",
                            "-video_track_timescale","1000",str(self.r/target)],check=True,capture_output=True)
        self.video_src=probe(self.r/"original.mp4")
        self.srcsha=sha(self.r/"original.mp4")
        self.renderhash=pixel_hashes(self.r/"master.mp4")
        self.src_pixels=pixel_hashes(self.r/"original.mp4")
        self.world=[]
        self.rows=[]
        self.scope={"episode":"TEST ONLY","scene_id":"SCENE-SYNTHETIC","scene_number":1,"version":"V1",
                    "first":0,"last":1,"source_sha256":self.srcsha,"source_time_base":str(self.video_src["tb"]),
                    "upstream_commit":UPSTREAM,"prior_cloud_native_sha256":[CLOUD],"actor_ids":["Synthetic"],
                    "required_prop_world_fields":["piano","cash","actual_native_placard_grips"],"required_prior_issue_ids":[]}
        for i,pt in enumerate(self.video_src["pts"]):
            raw=sha(self.r/"ren"/f"f{i}.png")
            actor={"root_world_matrix":MAT,"root_world_xyz":[0,0,0],"rig_equivalent":True,"misc":"Synthetic 1",
                   "left_hand":{"distal_endpoint_world_xyz":[0,0,0]},"right_hand":{"distal_endpoint_world_xyz":[0,0,0]},
                   "left_foot":{"evaluated_sole_xyz":[0,0,0]},"right_foot":{"evaluated_sole_xyz":[0,0,0]}}
            w={"ordinal":i,"pts":pt,"scene_native_sha256":NATIVE,"native_raw_frame_sha256":raw,
               "camera_matrix":MAT,"camera_world_xyz":[0,0,1],"ground_landmark_world_xyz":[0,0,0],"camera_lens":24,"actor_samples":{"Synthetic":actor}, "piano":{"held":False},"cash":{"held":False},"actual_native_placard_grips":{}}
            self.world.append(w)
            self.rows.append({"ordinal":i,"source_pts":pt,"actual_native_sha256":NATIVE,"native_raw_png_sha256":raw,
                    "native_raw_rgb24_sha256":self.renderhash[i],"captioned_render_png_sha256":raw,
                    "captioned_render_rgb24_sha256":self.renderhash[i],
                    "native_world_json_sha256":hashlib.sha256(json.dumps(w,indent=2).encode()).hexdigest()})
        for n,v in (("workflow.yml","test workflow"),("recipe.json",'{"synthetic": true}'),
                    ("adapter.py","print('synthetic adapter only')"),("job.log","SYNTHETIC ONLY\n"+"\n".join(PROTOCOLS["superhero-full/1"]["markers"])+"\n")):
            (self.r/n).write_text(v)
        pinned=[];protocol=PROTOCOLS["superhero-full/1"]
        for name in protocol["essential"]:
            local="build/"+name;path=self.r/local;path.parent.mkdir(parents=True,exist_ok=True);path.write_text("synthetic public file "+name)
            pinned.append({"repo_path":"docs/test/"+name,"local":self.pin(local)})
        self.dump("recipe.json",{"files":{x:self.pin("build/"+x) for x in protocol["essential"]}})
        for name,rp in (("workflow.yml",".github/workflows/test.yml"),("recipe.json","docs/test/manifest.json")):
            pinned.append({"repo_path":rp,"local":self.pin(name)})
        self.receipt={"scope":{"actual_github":{"GITHUB_RUN_ID":"1","GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":COMMIT},
            "scope_range":[0,1],"formal_qa_pass":False,"formal_production_start":False,"no_private_reference_input":True,
            "source_identity_sha256":self.srcsha,"docs_manifest_sha256":sha(self.r/"recipe.json"),"upstream_commit":UPSTREAM},
            "fresh_native_sha256":NATIVE,"historical_cloud_candidate_native_sha256":CLOUD,
            "same_native_binary_claim":False,"mixed_cloud_pixels":False,"source_visual_qa_pending":True,
            "whole_scene_source_qa_pass":False,"no_raw_source_or_native_artifact":True,
            "actual_current_required_misc_clean_reopen":True,"original_native_rig_fingerprint_equal":True,"cash_raw_sha256":ASSET,"cash_compatible_sha256":ASSET}
        self.layout={"receipt":"receipt.json","frame_manifest":"frames.json","world":"world.json","master":"master.mp4","preview":"preview.mp4"}
        self.packet={"schema":"jax-remote-native/1","producer_id":"producer","reviewer_ids":{"qa5":"qa5-person","root":"root-person"},
                     "scope":self.scope,"remote":{"repository":"decadentnz03-svg/ro","head_sha":COMMIT,"branch":"jax/synthetic",
                        "run_id":1,"run_attempt":1,"workflow_id":2,"workflow_path":".github/workflows/test.yml","job_id":3,"job_name":"synthetic",
                        "artifact_id":4,"artifact_name":"synthetic-full","artifact_protocol":"superhero-full/1","required_steps":PROTOCOLS["superhero-full/1"]["steps"],
                        "pinned_files":pinned,"adapter_repo_path":"docs/test/"+protocol["adapter"],"recipe_manifest_repo_path":"docs/test/manifest.json","recipe_manifest_sha256":sha(self.r/"recipe.json"),
                        "job_log":self.pin("job.log"),"required_log_markers":PROTOCOLS["superhero-full/1"]["markers"],
                        "fresh_native_sha256":NATIVE,"input_checks":[{"name":"synthetic raw asset","expected_sha256":ASSET,"receipt_path":["cash_raw_sha256"]},{"name":"synthetic compatible asset","expected_sha256":ASSET,"receipt_path":["cash_compatible_sha256"]}],
                        "layout":self.layout}}
        self.archive()
        self.make_private()

    def pin(self,n):
        p=self.r/n;return {"path":n,"sha256":sha(p),"bytes":p.stat().st_size}

    def dump(self,n,j):
        (self.r/n).write_text(json.dumps(j,indent=2));return self.pin(n)

    def archive(self):
        man={"source_identity_sha256":self.srcsha,"actual_native_sha256":NATIVE,"source_time_base":self.scope["source_time_base"],
             "decoded_master_rgb_exact_all":True,"frame_count":2,"rows":self.rows}
        self.dump("frames.json",man);self.dump("world.json",{"actual_native_sha256":NATIVE,"rows":self.world})
        for k,n in (("full_lossless_master","master.mp4"),("derived_preview","preview.mp4"),
                    ("framehash_manifest","frames.json"),("actual_world_track","world.json")):
            self.receipt[k]={"file":n,"sha256":sha(self.r/n)}
        self.dump("receipt.json",self.receipt)
        with zipfile.ZipFile(self.r/"artifact.zip","w") as z:
            for n in self.layout.values():z.write(self.r/n,n)
        self.packet["remote"]["artifact"]=self.pin("artifact.zip")

    def obs(self,role):
        remote=self.packet["remote"];repo={"full_name":remote["repository"]}
        return {"transport":"authorized GitHub connector live read","role":role,"reviewer_id":self.packet["reviewer_ids"][role],
                "observed_utc":TIMES[2],
                "run":{"id":1,"head_sha":COMMIT,"head_branch":remote["branch"],"repository":repo,"head_repository":repo,
                       "workflow_id":2,"path":remote["workflow_path"],"run_attempt":1,"event":"push",
                       "status":"completed","conclusion":"success","created_at":TIMES[1],"updated_at":TIMES[1]},
                "job":{"id":3,"run_id":1,"name":"synthetic","status":"completed","conclusion":"success",
                       "steps":[{"name":k,"status":"completed","conclusion":"success"} for k in remote["required_steps"]]},
                "artifact":{"id":4,"name":"synthetic-full","expired":False,"digest":"sha256:"+remote["artifact"]["sha256"],
                            "size_in_bytes":remote["artifact"]["bytes"],"created_at":TIMES[1],
                            "workflow_run":{"id":1,"head_sha":COMMIT,"head_branch":remote["branch"]}},
                "commit":{"sha":COMMIT},"pinned_files":{x["repo_path"]:{"ref":COMMIT,"git_blob_sha":git_blob(self.r/x["local"]["path"]),
                    "sha256":x["local"]["sha256"]} for x in remote["pinned_files"]},
                "job_log_sha256":remote["job_log"]["sha256"],"verified_contract_basis_sha256":contract_basis(self.packet),"verified_contract_notes":"synthetic fixture only"}

    def make_private(self):
        phase=[]
        for i,row in enumerate(self.rows):
            phase.append({"ordinal":i,"source_pts":row["source_pts"],"source_rgb_sha256":self.src_pixels[i],
                          "render_rgb_sha256":self.renderhash[i],"actual_remote_world_row_basis_sha256":digest(self.world[i]),
                          "phase_id":"synthetic phase","source_visibility":{"Synthetic":"visible"},
                          "action_state":{"Synthetic":"still"},"contact_state":{"Synthetic":"synthetic test"},
                          "camera_state":{"name":"synthetic"},"prop_state":{"state":"not held"},
                          "actor_samples":{"Synthetic":{"visibility":"VISIBLE","reason":"synthetic", "motion_note":"synthetic still",
                              "root_vs_camera":{"visibility":"VISIBLE","reason":"synthetic","root_world_xyz":[0,0,0],"ground_landmark_world_xyz":[0,0,0],"camera_world_xyz":[0,0,1],"movement_note":"synthetic still"},
                              "hand_prop":{"visibility":"NOT_APPLICABLE","reason":"synthetic no prop"},
                              "native_attachment":{"visibility":"NOT_APPLICABLE","reason":"synthetic no attachment"},
                              **{side+"_foot":{"visibility":"VISIBLE","reason":"synthetic","phase":"PLANTED","evaluated_sole_xyz":[0,0,0],"world_xy":[0,0],"surface_z":0,"sole_gap_z":0,"plant_reference_world_xy":[0,0],"planted_drift_xy":[0,0]} for side in ("left","right")}}}})
        pp={"source_video":self.pin("original.mp4"),"normal_silent_pair":self.pin("normal.mp4"),"slow_silent_pair":self.pin("slow.mp4"),
            "slow_factor":"2","phase_motion_evidence":self.dump("phase.json",{"scene_id":self.scope["scene_id"],
                  "source_sha256":self.srcsha,"fresh_native_sha256":NATIVE,"rows":phase}),
            "open_issue_register":self.dump("issues.json",{"fresh_native_sha256":NATIVE,"open_issues":[],"issues":[],"no_prior_issues_reason":"synthetic no history"}),
            "remote_scope_authorization":self.dump("auth.json",{"episode":self.scope["episode"],"scene_id":self.scope["scene_id"],
                   "source_sha256":self.srcsha,"recipe_manifest_sha256":self.packet["remote"]["recipe_manifest_sha256"],
                   "source_range":[0,1],"root_authorized_remote_candidate":True,"actual_authorization_utc":TIMES[0],
                   "authorization_evidence":self.dump("auth-evidence.json",{"synthetic":"test only"})}),
            "editable_backup":{"status":"not_available_explained","explanation":"synthetic fixture only"}}
        pp["source_scene_intent"]=self.dump("intent.json",{"source_sha256":self.srcsha,
            "scene_id":self.scope["scene_id"],"first":0,"last":1,"story_intent":"synthetic",
            "source_viewing":{"method":"synthetic"},"lead_in":None,"payoff":None,
            "shots":[{"id":"S1","first":0,"last":1}],
            "phases":[{"id":"synthetic phase","first":0,"last":1,"actor_ids":["Synthetic"],"key_ordinals":[0,1],
                        **{k:"synthetic evidence" for k in PHASE_FIELDS}}]})
        pp["source_context_evidence"]=self.dump("context.json",{"source_sha256":self.srcsha,"scene_id":self.scope["scene_id"],"lead_in":None,"payoff":None})
        pp["cuts_continuity"]=self.dump("cuts.json",{"source_sha256":self.srcsha,
            "scene_id":self.scope["scene_id"],"fresh_native_sha256":NATIVE,"cuts":[]})
        pp["recovery_plan"]=self.dump("recovery.json",{"synthetic":"test only"})
        self.packet["private"]=pp

    def signed(self,obs):
        basis=digest({k:v for k,v in self.packet.items() if k!="reviews"})
        catalog={k:self.packet["private"][k]["sha256"] for k in ("source_video","normal_silent_pair","slow_silent_pair","phase_motion_evidence","source_scene_intent","source_context_evidence","cuts_continuity","open_issue_register","recovery_plan","remote_scope_authorization")}
        catalog.update({"remote_"+k:sha(self.r/v) for k,v in self.layout.items()})
        catalog["remote_job_log"]=sha(self.r/"job.log")
        refs=[{"name":k,"sha256":v} for k,v in catalog.items()]
        self.packet["reviews"]=[{"role":o["role"],"reviewer_id":o["reviewer_id"],"reviewed_utc":TIMES[3],
             "decision":"PASS","evidence_basis_sha256":basis,"live_observation_sha256":digest(o),
             "fresh_native_sha256":NATIVE,"method":"decoded_sequential_plus_tracking",
             "actual_normal_slow_and_chronology_review":True,"actual_context_chronology_review":True,"actual_preview_review":True,"open_issues":[],
             "fourteen_canonical_checks":[{"number":i,"status":"PASS","evidence_refs":refs} for i in range(1,15)]} for o in obs]

    def technical(self,obs=None):
        out=Path(tempfile.mkdtemp(dir=self.r/"release"))
        return tech(self.packet,self.r,out,[self.obs("qa5")] if obs is None else obs)

    def test_full_actual_media_byte_structure_only(self):
        obs=[self.obs("qa5"),self.obs("root")];self.signed(obs)
        t=self.technical(obs)
        self.assertEqual(full_private(self.packet,self.r,t),self.packet["reviews"][0]["evidence_basis_sha256"])

    def test_actual_context_source_pixels_and_clock(self):
        doc={"source_sha256":self.srcsha,"scene_id":self.scope["scene_id"],"lead_in":None}
        spec={"payoff":{"first":0,"last":1},"lead_in":None}
        subprocess.run(["ffmpeg","-v","error","-framerate","1","-i",str(self.r/"src"/"f%d.png"),"-an",
                        "-c:v","libx264rgb","-crf","0","-threads","1","-pix_fmt","rgb24","-video_track_timescale","1000",
                        str(self.r/"original-slow.mp4")],check=True,capture_output=True)
        doc["payoff"]={"normal_silent_source":self.pin("original.mp4"),"slow_silent_source":self.pin("original-slow.mp4"),"slow_factor":"2",
            "rows":[{"ordinal":n,"source_pts":pt,"source_rgb_sha256":self.src_pixels[n],"actual_source_png":self.pin(f"src/f{n}.png")}
                    for n,pt in enumerate(self.video_src["pts"])]}
        check_source_context(doc,self.scope,spec,self.r/"original.mp4",self.video_src,self.r,(8,8))
        doc["payoff"]["rows"][1]["actual_source_png"]=self.pin("ren/f1.png")
        with self.assertRaisesRegex(Blocked,"context retained source PNG"):
            check_source_context(doc,self.scope,spec,self.r/"original.mp4",self.video_src,self.r,(8,8))

    def test_missing_live_observation_and_producer_self_observer(self):
        with self.assertRaisesRegex(Blocked,"observer required"):self.technical([])
        fake=self.obs("qa5");fake["reviewer_id"]="producer"
        with self.assertRaisesRegex(Blocked,"not independent"):self.technical([fake])

    def test_fake_live_commit_or_artifact_metadata_rejected(self):
        a=self.obs("qa5");a["run"]["head_sha"]="c"*40
        with self.assertRaisesRegex(Blocked,"run identity"):self.technical([a])
        a=self.obs("qa5");a["artifact"]["digest"]="sha256:"+"f"*64
        with self.assertRaisesRegex(Blocked,"artifact identity"):self.technical([a])

    def test_mismatched_world_row_rejected_even_resigned(self):
        self.world[0]["camera_lens"]=30
        self.archive()
        with self.assertRaisesRegex(Blocked,"world record bytes"):self.technical()

    def test_forbidden_old_cloud_native_and_mixed_render_rejected(self):
        self.receipt["historical_cloud_candidate_native_sha256"]=NATIVE;self.archive()
        with self.assertRaisesRegex(Blocked,"old cloud native"):self.technical()
        self.receipt["historical_cloud_candidate_native_sha256"]=CLOUD
        self.rows[1]["actual_native_sha256"]=CLOUD;self.archive()
        with self.assertRaisesRegex(Blocked,"mixed provider"):self.technical()

    def test_still_only_or_extra_artifact_rejected(self):
        with zipfile.ZipFile(self.r/"artifact.zip","a") as z:z.writestr("extra.png",b"fake")
        self.packet["remote"]["artifact"]=self.pin("artifact.zip")
        with self.assertRaisesRegex(Blocked,"allowlist mismatch"):self.technical()

    def test_unrelated_same_clock_comparison_rejected_even_resigned(self):
        self.packet["private"]["normal_silent_pair"]=self.pin("wrong.mp4")
        obs=[self.obs("qa5"),self.obs("root")];self.signed(obs)
        with self.assertRaisesRegex(Blocked,"not actual exact aligned RGB"):
            full_private(self.packet,self.r,self.technical(obs))

    def test_unrelated_same_clock_preview_rejected(self):
        self.r.joinpath("preview.mp4").write_bytes(self.r.joinpath("original.mp4").read_bytes());self.archive()
        with self.assertRaisesRegex(Blocked,"preview is not sufficiently related"):self.technical()
    def test_arbitrary_required_steps_rejected(self):
        self.packet["remote"]["required_steps"]=["fake1","fake2","fake3"]
        with self.assertRaisesRegex(Blocked,"required successful"):self.technical()
    def test_bad_cut_partition_and_arbitrary_na_rejected(self):
        x=json.loads((self.r/"intent.json").read_text());x["shots"]=[{"id":"S1","first":0,"last":0},{"id":"S2","first":1,"last":1}]
        self.packet["private"]["source_scene_intent"]=self.dump("intent.json",x)
        obs=[self.obs("qa5"),self.obs("root")];self.signed(obs)
        with self.assertRaisesRegex(Blocked,"missing/extra internal cut"):full_private(self.packet,self.r,self.technical(obs))
        self.make_private();self.signed(obs);self.packet["reviews"][0]["fourteen_canonical_checks"][0].update(status="NA",evidence_reason="arbitrary")
        with self.assertRaisesRegex(Blocked,"arbitrary N/A"):full_private(self.packet,self.r,self.technical(obs))
    def test_bounded_authorization_and_review_order(self):
        auth=json.loads((self.r/"auth.json").read_text());auth.pop("actual_authorization_utc")
        auth["actual_authorization_utc_interval"]=[TIMES[0],TIMES[1]]
        auth["authorization_interval_evidence"]=self.dump("interval-evidence.json",{"synthetic":"test only"})
        self.packet["private"]["remote_scope_authorization"]=self.dump("auth.json",auth)
        obs=[self.obs("qa5"),self.obs("root")];self.signed(obs)
        self.assertTrue(full_private(self.packet,self.r,self.technical(obs)))
        self.packet["reviews"][1]["reviewed_utc"]=TIMES[2]
        with self.assertRaisesRegex(Blocked,"root approval precedes QA5"):full_private(self.packet,self.r,self.technical(obs))
        auth["actual_authorization_utc_interval"]=[TIMES[0],TIMES[2]]
        self.packet["private"]["remote_scope_authorization"]=self.dump("auth.json",auth);self.signed(obs)
        with self.assertRaisesRegex(Blocked,"ambiguous/late"):full_private(self.packet,self.r,self.technical(obs))

    def test_principal_specific_actual_media_shape(self):
        self.scope["actor_ids"]=["JAX","MOM"];self.scope["required_prop_world_fields"]=["clipper_grip_gap","tail_endpoint_gap","actual_source_projection","native_actor_hair_blob_identity"]
        remote=self.packet["remote"];remote["artifact_protocol"]="principal-full/1"
        names=["repo/assets/cast/jax/avatar.json","repo/scripts/stage.py","repo/lab/v2/face.py","repo/handoff/face/RbxFacePanelRig_v0.1_MrXen0.zip","preflight/props/cc0-food/apple.glb","preflight/props/cc0-food/lemon.glb","preflight/props/cc0-food/Textures/colormap.png"]
        remote["input_checks"]=[{"name":n,"expected_sha256":ASSET} for n in names]
        (self.r/"job.log").write_text("\n".join("verified existing public CI source "+n+" "+ASSET for n in names));remote["job_log"]=self.pin("job.log")
        prworld=[];prrows=[]
        for i,row in enumerate(self.rows):
            prworld.append({"ordinal":i,"source_pts":row["source_pts"],"camera_world_matrix":MAT,"camera_lens":24,
             "JAX_root":[0,0,0],"MOM_root":[0,0,0],"camera_world":[0,0,1],
             "native_existing_joint_world_matrices":{a:{str(n):MAT for n in range(6)} for a in ("Jax","Mom")},
             "feet_actual_sole_world":{a:{side:[0,0,0] for side in ("Left","Right")} for a in ("JAX","MOM")},
             "misc_current":1,"misc_expected":1,"misc_MOM":2,"JAX_cuff_world":[0,0,0],"MOM_native_distal_grip":[0,0,0],
             "clipper_grip_gap":0,"tail_endpoint_gap":None,"actual_source_projection":{},"native_actor_hair_blob_identity":{},
             "overlap_candidates":[],"actual_tooth_surface_depth_witnesses":[]})
            prrows.append({"ordinal":i,"source_pts_numeric":row["source_pts"],"source_time_base":self.scope["source_time_base"],
             "actual_render_sha256":row["native_raw_png_sha256"],"actual_render_decoded_rgb_sha256":self.renderhash[i],
             "lossless_master_decoded_rgb_sha256":self.renderhash[i]})
        a={"receipt":self.r/"pr-receipt.json","frame_manifest":self.r/"pr-frames.json","world":self.r/"pr-world.json",
           "master":self.r/"master.mp4","preview":self.r/"preview.mp4","reconstruction":self.r/"pr-reconstruction.json",
           "runner_identity":self.r/"pr-identity.json","readme":self.r/"pr-README.txt"}
        self.dump("pr-world.json",{"production_receipt":None,"not_source_QA_pass":True,"clean_reopen_actual":True,
          "native_checkpoint_sha256":NATIVE,"source_reference_sha256":self.srcsha,"source_frames_numeric":2,
          "native_original_body_rig_diff":[{"topology_exact":True,"pivot_exact":True,"parent_exact":True,"source_mesh_sha256":ASSET}],
          "required_packed_native_misc_actual":[{"packed":True,"nonblank":True,"actual_float_pixel_digest":ASSET}],
          "actual_current_all_frames":prworld})
        self.dump("pr-reconstruction.json",{"actual_source_media_available":False,"not_source_QA_pass":True,
          "actual_reconstructed_native_sha256":NATIVE,"actual_pose_checks_all130":True,"actual_native_original_body_pivots_geometry":True,
          "actual_Misc_native_all130":True,"current_cloud_source_reference_sha256":self.srcsha})
        self.dump("pr-frames.json",{"not_source_QA_pass":True,"separate_lineage_do_not_mix":True,
          "cloud_native_reference_sha256":CLOUD,"actual_reconstructed_native_sha256":NATIVE,"source_sha256_metadata":self.srcsha,
          "actual_native_readback_sha256":sha(a["world"]),"actual_lossless_master":{"sha256":sha(a["master"]),"exact_actual_raw_RGB_binding_verified":True},
          "actual_compact_silent_preview":{"sha256":sha(a["preview"])},"actual_frames":prrows})
        self.dump("pr-receipt.json",{"github_run_id":"1","github_workflow_commit":COMMIT,"source_QA_pending":True,
          "actual_native_sha256":NATIVE,"actual_frame_count":2,"source_reference_sha256":self.srcsha,
          "frame_manifest_sha256":sha(a["frame_manifest"]),"actual_native_readback_sha256":sha(a["world"]),
          "actual_lossless_master_sha256":sha(a["master"]),"actual_compact_preview_sha256":sha(a["preview"])})
        a["readme"].write_text("SYNTHETIC ONLY")
        self.dump("pr-identity.json",{"run_id":"1","run_attempt":"1","commit":COMMIT,"source_visual_qa_pending":True,
          "same_cloud_native_binary_claim":False,"no_raw_source_native_or_rig_upload":True,
          "manifest_sha256":remote["recipe_manifest_sha256"],"actual_full_lossless_decoded_rgb_verified":True,
          "actual_native_sha256":NATIVE,"actual_output_sha256":{v.name:sha(v) for k,v in a.items() if k!="runner_identity"}})
        v=principal_tech(self.packet,self.r,a,{"qa5":"synthetic"},{"qa5":TIMES[2]},TIMES[1])
        self.assertEqual(v["rgb"],self.renderhash)

    def test_principal_r5d_exact_route_and_wrong_scope(self):
        # Synthetic metadata assertions only; no claim of actual remote media/live identity.
        current=copy.deepcopy(self.packet)
        rr=current["remote"];rr["artifact_protocol"]=PR_R5D_PROTOCOL;rr["head_sha"]=PR_R5D_HEAD
        ss=current["scope"];ss.update(source_sha256=PR_R5D_SOURCE_SHA,first=0,last=129,scene_number=1,
           actor_ids=["JAX","MOM"],source_time_base="1/15360",prior_cloud_native_sha256=[PR_R5D_CLOUD],
           required_prop_world_fields=list(PROTOCOLS[PR_R5D_PROTOCOL]["props"]))
        self.assertEqual(scope_fields(current),ss)
        rr["artifact_protocol"]="principal-full/1"
        with self.assertRaisesRegex(Blocked,"historical protocol"):scope_fields(current)
        rr["artifact_protocol"]=PR_R5D_PROTOCOL;ss["last"]=128
        with self.assertRaisesRegex(Blocked,"wrong corrected PRINCIPAL scope"):scope_fields(current)

    def test_principal_r5d_exact_recipe_contract_rejects_wrong_path_and_hash(self):
        # Mock only file_ref/get_json in the narrow unit test; actual live/media tests remain unchanged.
        from unittest.mock import patch
        rr={"head_sha":PR_R5D_HEAD,"branch":"jax/principal-r5d-github-full-scene001","run_id":52878194283,
            "job_id":163700149095,"workflow_id":475091867,"run_attempt":1,"artifact_id":18296450974,
            "recipe_manifest_repo_path":PR_R5D_PREFIX+"/manifest.json","recipe_manifest_sha256":PR_R5D_MANIFEST_SHA,
            "adapter_repo_path":PR_R5D_PREFIX+"/"+PROTOCOLS[PR_R5D_PROTOCOL]["adapter"],"workflow_path":PR_R5D_WORKFLOW,
            "input_checks":[{"name":f"input-{i}","expected_sha256":ASSET} for i in range(14)]}
        manifest={k:{"sha256":v} for k,v in PR_R5D_FILES.items()}
        pin={PR_R5D_PREFIX+"/"+k:{"local":{"sha256":v}} for k,v in PR_R5D_FILES.items()}
        pin[rr["recipe_manifest_repo_path"]]={"local":{"sha256":PR_R5D_MANIFEST_SHA}}
        pin[PR_R5D_WORKFLOW]={"local":{"sha256":PR_R5D_WORKFLOW_SHA}}
        inp={"inputs":[{"runner_relative_path":f"input-{i}","sha256":ASSET} for i in range(14)]}
        with patch("check_remote_native.file_ref",return_value=self.r/"recipe.json"),patch("check_remote_native.get_json",return_value=inp):
            check_pr_r5d_contract(rr,pin,manifest,self.r)
            bad=copy.deepcopy(rr);bad["adapter_repo_path"]=PR_R5D_PREFIX+"/ci-public-principal/prepare_and_render_public_ci.py"
            with self.assertRaisesRegex(Blocked,"wrong corrected PRINCIPAL recipe/adapter"):check_pr_r5d_contract(bad,pin,manifest,self.r)
            bad=copy.deepcopy(rr);bad["recipe_manifest_sha256"]=ASSET
            with self.assertRaisesRegex(Blocked,"wrong corrected PRINCIPAL recipe/adapter"):check_pr_r5d_contract(bad,pin,manifest,self.r)
            bad=copy.deepcopy(pin);rel=PR_R5D_REL+"SCENE01-R5d-numeric-native-recipe.json";bad[PR_R5D_PREFIX+"/"+rel]["local"]["sha256"]=ASSET
            with self.assertRaisesRegex(Blocked,"wrong corrected PRINCIPAL required recipe bytes"):check_pr_r5d_contract(rr,bad,manifest,self.r)
            bad=copy.deepcopy(rr);bad["input_checks"]=rr["input_checks"][:-1]
            with self.assertRaisesRegex(Blocked,"exact 14 public input"):check_pr_r5d_contract(bad,pin,manifest,self.r)
            bad=copy.deepcopy(rr);bad["head_sha"]=COMMIT
            with self.assertRaisesRegex(Blocked,"wrong corrected PRINCIPAL actual authorized run"):check_pr_r5d_contract(bad,pin,manifest,self.r)

    def test_sh_r5d_current_route_and_historical_downgrade_blocked(self):
        import check_remote_native as c
        p=copy.deepcopy(self.packet);r=p["remote"];r.update(artifact_protocol=c.SH_R5D_PROTOCOL,head_sha=c.SH_R5D_HEAD)
        s=p["scope"];s.update(source_sha256=c.SH_R5D_SOURCE,first=0,last=101,scene_number=1,actor_ids=c.SH_R5D_ACTORS,
           source_time_base="1/15360",prior_cloud_native_sha256=[c.SH_R5D_CLOUD],required_prop_world_fields=list(c.PROTOCOLS[c.SH_R5D_PROTOCOL]["props"]))
        self.assertEqual(c.scope_fields(p),s)
        r["artifact_protocol"]="superhero-full/1"
        with self.assertRaisesRegex(Blocked,"historical profile"):c.scope_fields(p)
        r["artifact_protocol"]=c.SH_R5D_PROTOCOL;s["last"]=100
        with self.assertRaisesRegex(Blocked,"current source/scope"):c.scope_fields(p)

    def test_sh_r5d_exact_uniform_recipe_contract_negative(self):
        import check_remote_native as c
        rr={"head_sha":c.SH_R5D_HEAD,"branch":"jax/superhero-r5d-uniform-full-scene001","run_id":52882666957,
            "job_id":163714966287,"workflow_id":475117368,"run_attempt":1,"artifact_id":18297410060,
            "artifact":{"sha256":c.SH_R5D_ARTIFACT_SHA,"bytes":50352319},"fresh_native_sha256":c.SH_R5D_NATIVE,
            "recipe_manifest_repo_path":c.SH_R5D_PREFIX+"/manifest.json","recipe_manifest_sha256":c.SH_R5D_MANIFEST_SHA,
            "adapter_repo_path":c.SH_R5D_PREFIX+"/"+c.PROTOCOLS[c.SH_R5D_PROTOCOL]["adapter"],"workflow_path":c.SH_R5D_WORKFLOW,
            "input_checks":[{"name":"test","receipt_path":list(p),"expected_sha256":v} for p,v in c.SH_R5D_INPUTS.items()]}
        manifest={k:{"sha256":v} for k,v in c.SH_R5D_FILES.items()}
        pins={c.SH_R5D_PREFIX+"/"+k:{"local":{"sha256":v}} for k,v in c.SH_R5D_FILES.items()}
        pins[rr["recipe_manifest_repo_path"]]={"local":{"sha256":c.SH_R5D_MANIFEST_SHA}}
        pins[c.SH_R5D_WORKFLOW]={"local":{"sha256":c.SH_R5D_WORKFLOW_SHA}}
        pins[c.SH_R5D_AUTH_PATH]={"local":{"sha256":c.SH_R5D_AUTH_PIN_SHA}}
        c.check_sh_r5d_contract(rr,pins,manifest,self.r)
        bad=copy.deepcopy(rr);bad["adapter_repo_path"]=c.SH_R5D_PREFIX+"/scripts/github_runner_scene001_full.py"
        with self.assertRaisesRegex(Blocked,"recipe/adapter path"):c.check_sh_r5d_contract(bad,pins,manifest,self.r)
        bad=copy.deepcopy(rr);bad["artifact"]["sha256"]=ASSET
        with self.assertRaisesRegex(Blocked,"actual run/native/artifact"):c.check_sh_r5d_contract(bad,pins,manifest,self.r)
        bad=copy.deepcopy(pins);bad[c.SH_R5D_AUTH_PATH]["local"]["sha256"]=ASSET
        with self.assertRaisesRegex(Blocked,"actual public authorization pin"):c.check_sh_r5d_contract(rr,bad,manifest,self.r)
        bad=copy.deepcopy(pins);bad[c.SH_R5D_PREFIX+"/scripts/verify_R5d_uniform_full.py"]["local"]["sha256"]=ASSET
        with self.assertRaisesRegex(Blocked,"required recipe bytes"):c.check_sh_r5d_contract(rr,bad,manifest,self.r)
        bad=copy.deepcopy(rr);bad["input_checks"][0]["expected_sha256"]=ASSET
        with self.assertRaisesRegex(Blocked,"CC0 input receipt pins"):c.check_sh_r5d_contract(bad,pins,manifest,self.r)

    def test_sh_r5d_missing_normalized_world_cannot_use_old_five_file_contract(self):
        import check_remote_native as c
        self.packet["remote"]["artifact_protocol"]=c.SH_R5D_PROTOCOL
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(Blocked,"artifact layout incomplete"):
                c.unpack_artifact(self.packet,self.r,Path(tmp))

    def test_stale_review_or_no_dual_live_rejected(self):
        obs=[self.obs("qa5"),self.obs("root")];self.signed(obs)
        with self.assertRaisesRegex(Blocked,"BOTH independent"):full_private(self.packet,self.r,self.technical([obs[0]]))
        t=self.technical(obs); self.packet["reviews"][0]["evidence_basis_sha256"]="f"*64
        with self.assertRaisesRegex(Blocked,"stale"):full_private(self.packet,self.r,t)


if __name__=="__main__":unittest.main()
