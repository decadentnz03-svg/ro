"""Synthetic generated color tiles and metadata only, NOT actual native or review evidence."""
import copy,json,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
import check_creative_v2 as c

def M():return [[float(i==j) for j in range(4)] for i in range(4)]
H="a"*64;PIX="b"*64;OLD="c"*64
def t(seconds):return f"2020-01-01T00:00:{seconds:02d}Z"

class CreativeFixture(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.r=Path(self.tmp.name)
  for k in ("src","render","wrong"):(self.r/k).mkdir()
  for i in range(4):
   Image.new("RGB",(16,16),(20+i,50,70)).save(self.r/"src"/f"f{i}.png")
   Image.new("RGB",(16,16),(200,10+i,40)).save(self.r/"render"/f"f{i}.png")
   Image.new("RGB",(16,16),(5,200,i)).save(self.r/"wrong"/f"f{i}.png")
  for d,name,fps,scale in (("src","source.mp4","2",1000),("src","source-slow.mp4","1",1000),
      ("render","creative.mp4","3",3000),("render","creative-slow.mp4","3/2",3000),
      ("wrong","wrong.mp4","3",3000),("wrong","wrong-slow.mp4","3/2",3000)):
   subprocess.run(["ffmpeg","-v","error","-threads","1","-framerate",fps,"-i",str(self.r/d/"f%d.png"),"-an",
     "-c:v","libx264rgb","-crf","0","-pix_fmt","rgb24","-threads","1","-video_track_timescale",str(scale),str(self.r/name)],check=True,capture_output=True)
  src=self.ref("source.mp4");receipt=self.dump("baseline.json",{"synthetic":"not actual approval"})
  self.people={"producer":"synthetic-producer","qa5":"synthetic-qa5","root":"synthetic-root"}
  profile={"episode":"SYNTHETIC","scene_id":"S01","source":src["sha256"],"range":[0,1],"minimum_context":[0,3],"provider":"LOCAL_V1","native":OLD,"basis":H,"release":receipt["sha256"]}
  self.mock=patch.dict(c.BASELINES,{"SYNTHETIC_ONLY":profile});self.mock.start();self.addCleanup(self.mock.stop)
  self.p={"schema":c.SCHEMA,"protocol_sha256":c.PROTOCOL_SHA,"episode":"SYNTHETIC","scene_id":"S01","provider":"ACTUAL_LOCAL_CREATIVE_V2","authority":self.people,
     "source":{"video":src,"fps":"2","time_base":"1/1000","frame_count":4,"scene_range":[0,1],"context_range":[0,3],
               "context_normal_silent":src,"context_slow_silent":self.ref("source-slow.mp4"),"slow_factor":"2"},
     "baseline":{"profile":"SYNTHETIC_ONLY","provider":"LOCAL_V1","native_sha256":OLD,"evidence_basis_sha256":H,"release":receipt}}
  ev=[]
  for i,name in enumerate(("setup","payoff")):
   v={"event_id":name,"source_ordinals":[i,i],"source_beat_ordinal":i,"source_beat_pts":500*i,"source_pts":[500*i,500*i],
     "status":"SOURCE_VERIFIED","depends_on":[] if i==0 else ["setup"]}
   v.update({k:"synthetic "+name+" "+k for k in c.SEMANTICS});ev.append(v)
  g={"source_sha256":src["sha256"],"scene_id":"S01","scene_range":[0,1],"script_intent_lock":"synthetic story only","events":ev}
  self.p["intent_graph"]=self.dump("graph.json",g)
  reg={"source_sha256":src["sha256"],"approved_source_baseline_receipt_sha256":receipt["sha256"],
      "roles":[{"actor_id":"synthetic","rig_fingerprint_sha256":H,"original_joint_ids":["joint"],"original_misc":{"1":PIX}}]}
  self.p["original_cast_registry"]=self.dump("registry.json",reg)
  mapping=[]
  for i,x in enumerate(ev):
   u=2*i;w=u+1;beat=u
   mapping.append({"source_event_id":x["event_id"],"source_event_sha256":c.digest(x),"v2_ordinals":[u,w],
      "v2_beat_ordinal":beat,"v2_beat_pts":beat*1000,"v2_pts":[u*1000,w*1000],
      "semantic_lock":{k:x[k] for k in c.SEMANTICS},"creative_change_rationale":"synthetic new angle and episode clock"})
  plan={"source_graph_sha256":self.p["intent_graph"]["sha256"],"source_sha256":src["sha256"],"scene_id":"S01","version":"CREATIVE_V2",
     "target_range":[0,3],"target_fps":"3","target_time_base":"1/3000","target_first_pts":0,
     "source_event_not_frame_parity":True,"script_intent_unchanged":True,"original_rig_misc_only":True,"creative_direction":"synthetic creative timing",
     "event_map":mapping,"internal_cuts":[{"first_right_ordinal":2,"source_event_id":"payoff","continuity_rationale":"synthetic camera cut"}],"creative_prop_ids":["synthetic"],"physical_policy":{"max_planted_absolute_gap_m":.02,"max_planted_drift_m":.05,"max_contact_gap_m":.02,"source_or_creative_scope_reason":"synthetic only","actual_policy_evidence":self.dump("policy.json",{"synthetic":"no actual threshold"})},"added_supporting_beats":[],"original_registry_sha256":self.p["original_cast_registry"]["sha256"]}
  self.p["creative_plan"]=self.dump("plan.json",plan)
  ep={"source_sha256":src["sha256"],"source_frame_count":4,"target_fps":"3","target_scene_plan_sha256":self.p["creative_plan"]["sha256"],
     "scenes":[{"scene_id":"S01","source_range":[0,1],"v2_range":[0,3]},{"scene_id":"S02","source_range":[2,3],"v2_range":[4,7]}],
     "authorized_max_extra_seconds":"10","budget_rationale":"synthetic extra beat","explicit_root_exception_for_budget":False}
  self.p["episode_plan"]=self.dump("episode.json",ep)
  intent_hash="d"*64;plan_hash="e"*64;obasis="f"*64
  original=self.dump("original-scope.json",{"schema":"jax-creative-V2-source-scope-proposal/1","scene_id":"S01","source_sha256":src["sha256"],"source_first":0,"source_last":1,
      "source_scene_approved_remote_release":{"sha256":receipt["sha256"]},"source_actual_intent":{"sha256":intent_hash},"v2_episode_director_plan":{"sha256":plan_hash}})
  prior=[]
  for i,role in enumerate(("qa5","root"),1):
   q={"role":role,"reviewer_id":self.people[role],"decision":"PASS","actual_reviewed_utc":t(i),"scope_file_sha256":original["sha256"],"scope_basis_sha256":obasis,
       "source_original_sha256":src["sha256"],"official_immutable_V1_remote_native_sha256":OLD,"official_immutable_V1_remote_basis_sha256":H,"scope_only":True,"not_v2_scene_final":True}
   if role=="root":q["actual_QA5_receipt_sha256"]=prior[0]["actual_review_evidence"]["sha256"]
   ref=self.dump(role+"-prior.json",q)
   prior.append({"role":role,"reviewer_id":self.people[role],"decision":"PASS","actual_reviewed_utc":t(i),"actual_review_evidence":ref})
  start=self.dump("original-start.json",{"scope_sha256":original["sha256"],"scope_basis_sha256":obasis,"source_actual_file_sha256":src["sha256"],
      "qa5_actual_receipt":prior[0]["actual_review_evidence"],"root_actual_receipt":prior[1]["actual_review_evidence"],"not_final_scene_pass":True,
      "genuine_QA5_root_receipts_same_basis_verified":True,"actual_start_utc":t(10),"approved_v2_frame_count":4,"approved_fps":3})
  orig_profile={"kind":"PR","scope":original["sha256"],"start":start["sha256"],"qa5":prior[0]["actual_review_evidence"]["sha256"],"root":prior[1]["actual_review_evidence"]["sha256"],
     "basis":obasis,"original_intent_input":intent_hash,"original_plan_input":plan_hash,"target_range":[0,3],"fps":"3"}
  self.mock2=patch.dict(c.ORIGINAL_SCOPE_PROFILES,{"SYNTHETIC_ONLY":orig_profile});self.mock2.start();self.addCleanup(self.mock2.stop)
  auth={"episode":"SYNTHETIC","scene_id":"S01","source_sha256":src["sha256"],"baseline_release_sha256":receipt["sha256"],
       "source_graph_sha256":self.p["intent_graph"]["sha256"],"creative_plan_sha256":self.p["creative_plan"]["sha256"],
       "episode_plan_sha256":self.p["episode_plan"]["sha256"],"registry_sha256":self.p["original_cast_registry"]["sha256"],
       "original_scope_receipt":original,"actual_start_receipt":start,"actual_start_utc":t(10),"original_scope_reviews":prior,"authorization_mode":"NEW_SCOPE",
       "original_authorization_basis_sha256":obasis,"original_scope_normalization":{"original_intent_input_sha256":intent_hash,"original_plan_input_sha256":plan_hash,
          "normalization_only_no_new_retroactive_scope":True,"actual_mapping_explanation":"synthetic only"}}
  self.p["authorization"]=self.dump("auth.json",{"basis":auth,"reviews":self.reviews(c.digest(auth),3)})
  self.write("synthetic.blend","SYNTHETIC NOT NATIVE")
  native=self.ref("synthetic.blend");ns=native["sha256"]
  self.write("reopen.log","Read blend synthetic.blend SYNTHETIC")
  wr=[];rr=[];fr=[]
  for i in range(4):
   actual={"rig_fingerprint_sha256":H,"root_world_matrix":M(),"native_joint_world":{"joint":M()},"misc_id":1,"misc_pixel_sha256":PIX,"visible":True}
   for side in ("left","right"):
    actual[side+"_hand"]={"distal_endpoint_world_xyz":[0,0,0],"contact_state":"HELD","prop_id":"synthetic","owner":"synthetic","actual_mesh_contact":{"hand_mesh":"synthetic-hand","prop_mesh":"synthetic-prop","measurement_method":"synthetic fixture","hand_surface_point_world":[0,0,0],"prop_surface_point_world":[0,0,0],"prop_polygon_index":0,"measured_closest_gap_m":0}}
    actual[side+"_foot"]={"phase":"PLANTED","evaluated_sole_xyz":[0,0,0],"world_xy":[0,0],"surface_z":0,"sole_gap_z":0,"plant_reference_world_xy":[0,0],"planted_drift_xy":[0,0],"actual_sole_mesh_surface_contact":{"sole_mesh":"synthetic","surface_mesh":"synthetic-ground","measurement_method":"synthetic","sole_sample_world":[0,0,0],"surface_hit_world":[0,0,0],"surface_polygon_index":0}}
   wr.append({"ordinal":i,"pts":i*1000,"native_sha256":ns,"camera":{"world_matrix":M(),"lens_mm":25+i},"global_shadows":True,
      "explanatory_caption_or_overlay_visible":False,"unintended_triangle_contacts":0,"actors":{"synthetic":actual},
      "props":{"synthetic":{"world_matrix":M(),"owner":"synthetic","contact_state":"held"}},"intentional_contact_exceptions":[]})
   raw=self.ref(f"render/f{i}.png");rgb=c.image_rgb(self.r/raw["path"])
   rr.append({"ordinal":i,"pts":i*1000,"native_sha256":ns,"actual_raw_frame":raw,"actual_saved_log_path":raw["path"],"raw_rgb_sha256":rgb})
   fr.append({"ordinal":i,"pts":i*1000,"native_sha256":ns,"raw_file_sha256":raw["sha256"],"raw_rgb_sha256":rgb,"actual_world_row_sha256":c.digest(wr[-1])})
  world={"native_sha256":ns,"clean_reopened_native_sha256":ns,"original_registry_sha256":self.p["original_cast_registry"]["sha256"],"clean_reopen_actual":True,
    "required_resources_packed_resolved":True,"no_custom_rig_or_extra_face_layer":True,"actual_reopen_log":self.ref("reopen.log"),
    "actual_actors":[{"actor_id":"synthetic","original_rig_fingerprint_sha256":H,"required_misc_actual":{"1":PIX},"misc_packed_nonblank":True}],"rows":wr}
  self.write("render.log",f"Read blend synthetic.blend\nACTUAL SYNTHETIC NATIVE {ns}\n"+"\n".join(f"Saved: render/f{i}.png" for i in range(4)))
  runtime=self.dump("runtime.json",{"current_native_sha256":ns,"actual_blender_version":"SYNTHETIC not Blender","actual_render_device":"synthetic","actual_render_backend":"synthetic","actual_render_engine":"synthetic",
      "actual_renderer_executable_sha256":H,"actual_driver_manifest_sha256":H,"samples":4,"threads":1,"dimensions":[16,16],"fps":"3"})
  receipt=self.dump("chunk.json",{"schema":"jax-creative-v2-current-native-chunk/1","native_sha256":ns,"provider":"ACTUAL_LOCAL_CREATIVE_V2",
     "actual_render_log":self.ref("render.log"),"actual_render_runtime_sha256":runtime["sha256"],"actual_exit_code":0,"actual_clean_reopened_native_sha256":ns,"actual_loaded_native_log_path":"synthetic.blend","actual_render_started_utc":t(10),"actual_render_completed_utc":t(11),"rows":rr})
  for q in fr:q["actual_render_receipt_sha256"]=receipt["sha256"]
  manifest={"native_sha256":ns,"provider":"ACTUAL_LOCAL_CREATIVE_V2","no_prior_or_other_provider_pixels":True,"rows":fr,"actual_native_chunk_receipts":[receipt]}
  events=[{"source_event_id":q["source_event_id"],"actual_key_ordinals":q["v2_ordinals"],
     "actual_world_row_sha256s":[c.digest(wr[i]) for i in q["v2_ordinals"]],"actual_render_rgb_sha256s":[fr[i]["raw_rgb_sha256"] for i in q["v2_ordinals"]],
     "actual_native_action_contact_story_observation":"synthetic only"} for q in mapping]
  self.p["candidate"]={"native_scene":native,"native_sha256":ns,"actual_render_runtime_sha256":runtime["sha256"],"actual_render_runtime_manifest":runtime,"actual_final_render_completed_utc":t(11),"normal_silent_master":self.ref("creative.mp4"),"slow_silent_master":self.ref("creative-slow.mp4"),"slow_factor":"2",
     "native_world_track":self.dump("world.json",world),"actual_frame_manifest":self.dump("manifest.json",manifest),
     "actual_internal_cut_evidence":self.dump("cuts.json",{"native_sha256":ns,"creative_plan_sha256":self.p["creative_plan"]["sha256"],"inbound_status":"NOT_APPLICABLE_INITIAL_SCENE","cuts":[{"first_right_ordinal":2,"left_ordinals":[0,1],"right_ordinals":[2,3],"source_event_id":"payoff","actual_render_rgb_sha256s":[q["raw_rgb_sha256"] for q in fr],"actual_world_row_sha256s":[c.digest(q) for q in wr],"actual_camera_and_gaze":"synthetic","actual_hand_foot_continuity":"synthetic","actual_prop_ownership_and_causal_state":"synthetic"}]}),
     "actual_event_witness":self.dump("events.json",{"source_graph_sha256":self.p["intent_graph"]["sha256"],"creative_plan_sha256":self.p["creative_plan"]["sha256"],"native_sha256":ns,"events":events})}
  self.p["issues"]=self.dump("issues.json",{"current_native_sha256":ns,"issues":[],"actual_no_issue_reason":"synthetic fixture only"})
  self.make_cold();self.sign()

 def write(self,n,x):(self.r/n).write_text(x)
 def ref(self,n):p=self.r/n;return {"path":n,"sha256":c.sha(p),"bytes":p.stat().st_size}
 def dump(self,n,x):self.write(n,json.dumps(x,indent=2));return self.ref(n)
 def read(self,n):return json.loads((self.r/n).read_text())
 def reviews(self,basis,start):
  result=[]
  for i,role in enumerate(("qa5","root")):
   r={"role":role,"reviewer_id":self.people[role],"decision":"PASS","evidence_basis_sha256":basis,"reviewed_utc":t(start+i),"notes":"synthetic fixture only"}
   r["actual_independent_review_receipt"]=self.dump(f"review-{role}-{start}.json",{**r,"actual_review_method":"SYNTHETIC ONLY"})
   result.append(r)
  return result
 def make_cold(self):
  clip=self.p["candidate"]["normal_silent_master"];cid="synthetic-cold";att={"viewer_id":cid,"actual_clip_sha256":clip["sha256"],"source_unexposed":True,"prior_frames_or_overview_seen":False,"expected_answers_or_script_seen":False,"not_producer_or_source_aware":True}
  watch={"viewer_id":cid,"actual_clip_sha256":clip["sha256"],"actual_play_start_utc":t(12),"actual_play_end_utc":t(14),"actual_watched_entire_scene":True,"audio_off":True,"explanatory_captions_hidden":True,"playback_speed":"1","viewing_method":"real_player","no_replay_before_answers":True}
  raw=self.dump("raw-answers.json",{"viewer_id":cid,"actual_clip_sha256":clip["sha256"],"questions":c.COLD_Q_VI,"answers":{q:"synthetic answer" for q in c.COLD_Q},"raw_answers_locked_utc":t(15)})
  score={"raw_answers_sha256":raw["sha256"],"actual_clip_sha256":clip["sha256"],"source_graph_sha256":self.p["intent_graph"]["sha256"],"scorer_id":self.people["qa5"],"expected_reveal_utc":t(16),"actual_scored_utc":t(17),"rubric":{k:{"score":2,"reason":"synthetic","actual_question_ids":["Q1"],"source_event_ids":["setup"]} for k in c.RUBRIC},"humor":2,"material_misunderstanding":False}
  self.p["cold_review"]=self.dump("cold.json",{**att,"actual_viewed_clip":clip,"actual_viewed_utc":t(14),"actual_playback_1x":True,"audio_off":True,"explanatory_captions_hidden":True,"viewing_method":"real_player","actual_cold_viewer_attestation":self.dump("att.json",{**att,"actual_attested_utc":t(11)}),"actual_viewing_receipt":self.dump("watch.json",watch),"raw_answers":raw,"source_aware_scoring_after_reveal":self.dump("score.json",score)})

 def sign(self):
  p=self.p;v=p["candidate"];need={"source_video":p["source"]["video"]["sha256"],"source_context_normal":p["source"]["context_normal_silent"]["sha256"],"source_context_slow":p["source"]["context_slow_silent"]["sha256"],"source_intent_graph":p["intent_graph"]["sha256"],"creative_plan":p["creative_plan"]["sha256"],"episode_plan":p["episode_plan"]["sha256"],"native_scene":v["native_scene"]["sha256"],"current_world":v["native_world_track"]["sha256"],"actual_frames":v["actual_frame_manifest"]["sha256"],"current_normal":v["normal_silent_master"]["sha256"],"current_slow":v["slow_silent_master"]["sha256"],"actual_event_witness":v["actual_event_witness"]["sha256"],"actual_internal_cuts":v["actual_internal_cut_evidence"]["sha256"],"current_issues":p["issues"]["sha256"],"cold_review":p["cold_review"]["sha256"]}
  p["reviews"]=self.reviews(c.digest(c.bare(p,"reviews")),20)
  for q in p["reviews"]:q.update(evidence_hashes=need,actual_source_aware=True,actual_full_normal_slow_chronological_scene_review=True,actual_physics_native_rig_misc_and_event_intent_review=True,actual_cold_result_review=True,actual_no_caption_or_audio_rescue=True,open_issues=[])

 def test_complete_synthetic_structure_new_v2_clock(self):
  t0=c.technical(self.p,self.r);self.assertEqual(t0["actual_frames"],4);self.assertEqual(t0["episode_planned_delta_seconds"],"2/3")
  self.assertEqual(c.final(self.p,self.r,t0),self.p["reviews"][0]["evidence_basis_sha256"])

 def test_wrong_v1_baseline(self):
  self.p["baseline"]["native_sha256"]=H
  with self.assertRaisesRegex(c.Blocked,"baseline/provider"):c.confirm_baseline(self.p,self.r)

 def test_causal_beat_reversal_and_budget(self):
  src,fps,_=c.source_media(self.p,self.r);q=self.read("plan.json");q["event_map"][0]["v2_beat_ordinal"]=3;q["event_map"][0]["v2_beat_pts"]=3000;q["event_map"][0]["v2_ordinals"]=[0,3];q["event_map"][0]["v2_pts"]=[0,3000]
  self.p["creative_plan"]=self.dump("plan.json",q)
  with self.assertRaisesRegex(c.Blocked,"reversed causality"):c.plan_contract(self.p,self.r,src,fps)
  q["event_map"][0].update(v2_beat_ordinal=0,v2_beat_pts=0,v2_ordinals=[0,1],v2_pts=[0,1000]);self.p["creative_plan"]=self.dump("plan.json",q)
  e=self.read("episode.json");e["target_scene_plan_sha256"]=self.p["creative_plan"]["sha256"];e["authorized_max_extra_seconds"]="0";self.p["episode_plan"]=self.dump("episode.json",e)
  with self.assertRaisesRegex(c.Blocked,"budget exceeded"):c.plan_contract(self.p,self.r,src,fps)

 def test_wrong_source_context_and_same_clock_wrong_master(self):
  original=self.p["source"]["context_normal_silent"];self.p["source"]["context_normal_silent"]=self.ref("wrong.mp4")
  with self.assertRaisesRegex(c.Blocked,"original normal/slow context"):c.source_media(self.p,self.r)
  self.p["source"]["context_normal_silent"]=original
  self.p["candidate"]["normal_silent_master"]=self.ref("wrong.mp4");self.p["candidate"]["slow_silent_master"]=self.ref("wrong-slow.mp4")
  with self.assertRaisesRegex(c.Blocked,"master raw RGB/world"):c.technical(self.p,self.r)

 def test_native_foot_reference_reset_and_contact(self):
  w=self.read("world.json");w["rows"][1]["actors"]["synthetic"]["left_foot"]["plant_reference_world_xy"]=[.01,0]
  w["rows"][1]["actors"]["synthetic"]["left_foot"]["planted_drift_xy"]=[-.01,0];self.p["candidate"]["native_world_track"]=self.dump("world.json",w)
  with self.assertRaisesRegex(c.Blocked,"reference reset"):c.technical(self.p,self.r)
  w["rows"][1]["actors"]["synthetic"]["left_foot"]["plant_reference_world_xy"]=[0,0];w["rows"][1]["actors"]["synthetic"]["left_foot"]["planted_drift_xy"]=[0,0]
  w["rows"][1]["unintended_triangle_contacts"]=1;self.p["candidate"]["native_world_track"]=self.dump("world.json",w)
  with self.assertRaisesRegex(c.Blocked,"contact/clock"):c.technical(self.p,self.r)

 def test_wrong_current_render_receipt_and_scope(self):
  j=self.read("chunk.json");j["native_sha256"]=OLD;fr=self.read("manifest.json");fr["actual_native_chunk_receipts"]=[self.dump("chunk.json",j)]
  self.p["candidate"]["actual_frame_manifest"]=self.dump("manifest.json",fr)
  with self.assertRaisesRegex(c.Blocked,"chunk native/provider"):c.technical(self.p,self.r)
  j=self.read("auth.json");j["basis"]["creative_plan_sha256"]="f"*64;self.p["authorization"]=self.dump("auth.json",j)
  with self.assertRaisesRegex(c.Blocked,"authorization does not bind"):c.scope_contract(self.p,self.r,self.people)

 def test_actual_original_receipt_and_physical_ray_gap(self):
  a=self.read("auth.json");a["basis"]["actual_start_receipt"]=self.dump("fake-start.json",{"synthetic":"unrelated"})
  self.p["authorization"]=self.dump("auth-invalid.json",a)
  with self.assertRaisesRegex(c.Blocked,"original genuine creative scope/START"):c.scope_contract(self.p,self.r,self.people)
  self.p["authorization"]=self.ref("auth.json")
  w=self.read("world.json");f=w["rows"][0]["actors"]["synthetic"]["left_foot"];f["evaluated_sole_xyz"][2]=.5;f["sole_gap_z"]=.5;f["actual_sole_mesh_surface_contact"]["sole_sample_world"][2]=.5
  self.p["candidate"]["native_world_track"]=self.dump("world.json",w)
  with self.assertRaisesRegex(c.Blocked,"planted evaluated sole mesh/contact ray"):c.technical(self.p,self.r)
  f["evaluated_sole_xyz"][2]=0;f["sole_gap_z"]=0;f["actual_sole_mesh_surface_contact"]["sole_sample_world"][2]=0
  w["rows"][0]["actors"]["synthetic"]["left_hand"]["actual_mesh_contact"]["prop_surface_point_world"][2]=.5
  w["rows"][0]["actors"]["synthetic"]["left_hand"]["actual_mesh_contact"]["measured_closest_gap_m"]=.5
  self.p["candidate"]["native_world_track"]=self.dump("world.json",w)
  with self.assertRaisesRegex(c.Blocked,"hand/prop mesh contact"):c.technical(self.p,self.r)

 def test_actual_release_separation_and_native_failure_before(self):
  # A genuinely released object may be farther from the hand; only held/contact enforce close contact.
  w=self.read("world.json");initial=copy.deepcopy(w);r=w["rows"][0];hand=r["actors"]["synthetic"]["left_hand"];hand.update(contact_state="RELEASE",owner=None,source_or_creative_release_cause_bound="synthetic release")
  r["props"]["synthetic"]["owner"]=None;r["actors"]["synthetic"]["right_hand"].update(contact_state="FREE",owner=None,prop_id=None);hand["actual_mesh_contact"]["prop_surface_point_world"]=[.18,0,0];hand["actual_mesh_contact"]["measured_closest_gap_m"]=.18
  self.p["candidate"]["native_world_track"]=self.dump("world.json",w)
  # Later exact world manifest is stale by construction; validates that release itself did not fail contact.
  with self.assertRaisesRegex(c.Blocked,"master raw RGB/world"):c.technical(self.p,self.r)
  # Restore initial world and make a real-parser-shaped synthetic pre-render failure, no fictional before image.
  self.p["candidate"]["native_world_track"]=self.dump("world.json",initial)
  self.write("before-native.blend","SYNTHETIC PRIOR FAILED NATIVE");old=self.ref("before-native.blend");self.write("before.log","Read blend before-native.blend ACTUAL SYNTHETIC "+old["sha256"])
  witness=self.dump("before-readback.json",{"actual_previous_native_sha256":old["sha256"],"actual_ordinal":0,"actual_pts":0,"actual_failed_measurement":"synthetic intersected mesh","actual_measurement_values":{"synthetic_overlap":1},"actual_readback_log":self.ref("before.log")})
  before=self.dump("before-failed.json",{"actual_native_sha256":old["sha256"],"ordinal":0,"pts":0,"source_event_id":"setup","actual_native_physical_failure":True,"prior_render_exists":False,"actual_failed_measurement":"synthetic intersected mesh","actual_readback_witness":witness})
  origin=self.dump("before-origin.json",{"actual_native_sha256":old["sha256"],"ordinal":0,"pts":0,"source_event_id":"setup","before_evidence_sha256":before["sha256"],"actual_observed_utc":t(10),"actual_previous_native":old})
  q=self.read("manifest.json")["rows"][0];ns=self.p["candidate"]["native_sha256"]
  j={"issue_id":"synthetic-native-before","status":"RESOLVED","source_event_id":"setup","current_native_sha256":ns,"actual_resolution":"synthetic native guard fix","before":before,"after":self.ref("render/f0.png"),"before_kind":"NATIVE_PHYSICAL_FAIL",
    "current_actual_event_ordinal":0,"current_actual_render_rgb_sha256":q["raw_rgb_sha256"],"current_actual_world_row_sha256":q["actual_world_row_sha256"],"before_actual_event_ordinal":0,"before_actual_pts":0,"before_actual_native_sha256":old["sha256"],"before_actual_origin_receipt":origin,"reported_utc":t(10)}
  j["retests"]=self.reviews(c.digest(j),18);self.p["issues"]=self.dump("issues.json",{"current_native_sha256":ns,"issues":[j]})
  self.sign()
  z=c.technical(self.p,self.r);self.assertEqual(c.final(self.p,self.r,z),self.p["reviews"][0]["evidence_basis_sha256"])
  j["before_kind"]="RENDERED_IMAGE";self.p["issues"]=self.dump("issues.json",{"current_native_sha256":ns,"issues":[j]})
  # It is intentionally impossible to assert a rendered-image before without the actual old image and log.
  with self.assertRaises((c.Blocked,KeyError)):c.issue_contract(self.p,self.r,ns,z["event_index"],z["plan"],z["actual_started_utc"])

 def test_wrong_issue_after_image(self):
  q=self.read("manifest.json")["rows"][0]
  j={"current_native_sha256":self.p["candidate"]["native_sha256"],"issues":[{"issue_id":"synthetic","status":"RESOLVED","source_event_id":"setup","current_native_sha256":self.p["candidate"]["native_sha256"],"actual_resolution":"synthetic only","before":self.ref("src/f0.png"),"after":self.ref("wrong/f0.png"),
    "current_actual_event_ordinal":0,"current_actual_render_rgb_sha256":q["raw_rgb_sha256"],"current_actual_world_row_sha256":q["actual_world_row_sha256"],"before_actual_event_ordinal":0,"before_actual_pts":0,"before_actual_native_sha256":OLD,"before_actual_render_rgb_sha256":c.image_rgb(self.r/"src/f0.png"),"reported_utc":t(10)}]}
  self.p["issues"]=self.dump("issues.json",j);z=c.technical(self.p,self.r)
  with self.assertRaisesRegex(c.Blocked,"before/after not current"):c.final(self.p,self.r,z)

 def test_wrong_current_cut_and_receipt(self):
  q=self.read("cuts.json");q["cuts"][0]["actual_render_rgb_sha256s"][0]=H
  self.p["candidate"]["actual_internal_cut_evidence"]=self.dump("cuts.json",q)
  with self.assertRaisesRegex(c.Blocked,"internal cut edge"):c.technical(self.p,self.r)
  j=self.read("auth.json");r=j["reviews"][0];d=self.read("review-qa5-3.json");d["reviewer_id"]="not-current-qa5"
  r["actual_independent_review_receipt"]=self.dump("review-qa5-3.json",d)
  self.p["authorization"]=self.dump("auth.json",j)
  with self.assertRaisesRegex(c.Blocked,"separate actual independent reviewer receipt"):c.scope_contract(self.p,self.r,self.people)

 def test_cold_exposure_chronology_score_and_stale_review(self):
  t0=c.technical(self.p,self.r);v=self.read("cold.json");v["viewer_id"]=self.people["qa5"];self.p["cold_review"]=self.dump("cold.json",v)
  with self.assertRaisesRegex(c.Blocked,"separate cold viewer"):c.final(self.p,self.r,t0)
  self.make_cold();v=self.read("cold.json");score=self.read("score.json");score["expected_reveal_utc"]=t(14);v["source_aware_scoring_after_reveal"]=self.dump("score.json",score);self.p["cold_review"]=self.dump("cold.json",v)
  with self.assertRaisesRegex(c.Blocked,"before expected reveal"):c.final(self.p,self.r,t0)
  self.make_cold();v=self.read("cold.json");score=self.read("score.json");score["rubric"]["intent"]["score"]=1;v["source_aware_scoring_after_reveal"]=self.dump("score.json",score);self.p["cold_review"]=self.dump("cold.json",v)
  with self.assertRaisesRegex(c.Blocked,"critical cold meaning"):c.final(self.p,self.r,t0)
  self.make_cold();self.sign();self.p["reviews"][1]["evidence_basis_sha256"]="f"*64
  with self.assertRaisesRegex(c.Blocked,"identity/basis/time"):c.final(self.p,self.r,t0)

if __name__=="__main__":unittest.main()
