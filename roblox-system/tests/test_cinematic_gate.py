import copy,sys,unittest,tempfile,subprocess,pathlib,shutil,json
ROOT=pathlib.Path(__file__).parents[1];sys.path.insert(0,str(ROOT/'06_qa'/'cinematic'));sys.path.insert(0,str(pathlib.Path(__file__).parent))
from gate import *
from cinematic_fixture import fixture,world_fixture
from world_gate import verify_world
from cli import review_template,validate_review
def codes(r):return {i['code'] for i in r.errors}
def evaluate(m,w,t,synthetic=True):
 t['manifest_digest']=digest(m);t['prop_proof']['manifest_digest']=digest(m);r=validate_plan(m,w)
 return validate_telemetry(m,w,t,r,allow_fixture=synthetic)
class Gate(unittest.TestCase):
 def setUp(self):self.m,self.w,self.t=fixture()
 def test_complete_synthetic_pass(self):
  r=evaluate(self.m,self.w,self.t);self.assertFalse(r.errors,r.obj());self.assertEqual(r.metrics['people_2plus'],.5)
 def test_synthetic_never_authorizes_real_production(self):
  self.assertIn('TELEMETRY_PRODUCER',codes(evaluate(self.m,self.w,self.t,False)))
 def test_ep2_old_direction_rows_no_routes(self):
  # EP2 old metadata had action/foreground strings but no place-owned routes or evaluated states.
  old={'episode':'legacy EP2 pattern','shots':[{'view':'station teacher','action':'question','foreground':'door'},{'view':'station teacher','action':'answer','foreground':'door'}]}
  self.assertIn('MISSING',codes(validate_plan(old,self.w)))
 def test_ep3_old_shotmap_no_routes(self):
  old={'episode':'legacy EP3 pattern','shots':[{'word':'chạy','place':'maze','view':'fixed preset','actor':'hero','act':'run'},{'word':'cửa','place':'fair','view':'fixed preset','actor':'hero','act':'run'}]}
  self.assertIn('MISSING',codes(validate_plan(old,self.w)))
 def test_actual_missing_projection_sample_blocks(self):
  self.t['samples'].pop();self.assertIn('SAMPLE_COVERAGE',codes(evaluate(self.m,self.w,self.t)))
 def test_cloned_same_layout_renamed_scaled(self):
  src=self.t['layouts']['place-a'];dst=self.t['layouts']['place-b']
  for i,(a,b) in enumerate(zip(src,dst)):
   b['asset_key']=a['asset_key'];b['lo']=[100+3*x for x in a['lo']];b['hi']=[100+3*x for x in a['hi']]
   self.m['places'][1]['layout'][i]['asset_key']=a['asset_key']
  self.assertIn('DUPLICATE_LAYOUT',codes(evaluate(self.m,self.w,self.t)))
 def test_same_subject_jump_cut_30deg_or_1_5x(self):
  s=self.m['shots'][1];s['subject']='actor-one';s['transition']['reason']='punchline';s['transition']['stressed_word']=True
  p=next(x for x in self.t['samples'] if x['frame']==self.m['shots'][0]['end'])
  q=next(x for x in self.t['samples'] if x['frame']==s['start'])
  q['camera']=copy.deepcopy(p['camera']);q['entities']['actor-one']=copy.deepcopy(p['entities']['actor-one'])
  self.assertIn('JUMP_CUT',codes(evaluate(self.m,self.w,self.t)))
 def test_ep3_eye_level_instead_of_player(self):
  for q in self.t['samples']:
   q['camera']['height']=5.2;q['camera']['forward']=[0,1,0]
  self.assertIn('PLAYER_CAMERA',codes(evaluate(self.m,self.w,self.t)))
 def test_static_route_fake_glide(self):
  s=self.m['shots'][0];a=next(x for x in self.t['samples'] if x['frame']==1)
  for q in self.t['samples']:
   if q['frame']<=s['end']:q['camera']=copy.deepcopy(a['camera'])
  self.assertIn('FAKE_MOVE',codes(evaluate(self.m,self.w,self.t)))
 def test_ep3_reset_actor_state_same_place(self):
  q=next(x for x in self.t['samples'] if x['frame']==self.m['shots'][1]['start']);q['entities']['actor-one']['instance']='recreated-actor';q['entities']['actor-one']['pos'][0]+=8
  c=codes(evaluate(self.m,self.w,self.t));self.assertIn('STATE_REBUILT',c);self.assertIn('STATE_TELEPORT',c)
 def test_no_visibility_evidence(self):
  self.t['samples'][0]['entities']['actor-one']['head_visible']=False
  self.assertIn('STORY_VISIBILITY',codes(evaluate(self.m,self.w,self.t)))
 def test_duplicate_camera_detected_actual(self):
  # Repeat shot 1 midpoint framing in same-place shot 4 (same target label not necessary).
  a=self.m['shots'][0];b=self.m['shots'][3]
  q0=next(x for x in self.t['samples'] if x['frame']==(a['start']+a['end'])//2)
  q1=next(x for x in self.t['samples'] if x['frame']==(b['start']+b['end'])//2)
  q1['camera']=copy.deepcopy(q0['camera']);b['subject']=a['subject'];q1['entities'][a['subject']]=copy.deepcopy(q0['entities'][a['subject']])
  self.assertIn('DUPLICATE_CAMERA',codes(evaluate(self.m,self.w,self.t)))
 def test_actual_reveal_event_metadata_not_enough(self):
  b=self.m['beats'][0];self.m['events']=[dict(id='reveal-event',entity='prop-box',kind='reveal',word=0,frame=1,why='actual prop should appear')];b['events']=['reveal-event']
  self.assertIn('EVENT_NOT_IMPLEMENTED',codes(evaluate(self.m,self.w,self.t)))
 def test_stale_review_and_pending_visual_gate_fail(self):
  ev={'actual_frame_numbers':required_frames(self.m),'files':[]};bd={'test':'a'};v=review_template(self.m,bd,ev);r=Report();validate_review(self.m,v,{'test':'changed'},ev,r)
  self.assertIn('REVIEW_HASH',codes(r));self.assertIn('REVIEW_AUTHORITY',codes(r));self.assertIn('REVIEW_SHOT',codes(r))
 def _complete_test_review(self):
  from cli import REVIEW_OVERALL,REVIEW_SHOT,WORLD_REVIEW
  from reference_review import REFERENCE_FIELDS
  ev={'actual_frame_numbers':required_frames(self.m),'actual_frame_rgb_sha256':{str(f):hashlib.sha256(('synthetic RGB fixture '+str(f)).encode()).hexdigest() for f in required_frames(self.m)},'files':[]};bd={'files':{'preview':'a'*64}};v=review_template(self.m,bd,ev)
  v.update(reviewer='synthetic test reviewer',authority='authorized_self',approval='approved',change_scope=dict(decision='explicitly_authorized',approved_changes='test-only rendering',unchanged_items='fixture source geometry unchanged',authority_basis='explicit unit-test-only fixture approval'))
  v['overall']={k:'pass' for k in REVIEW_OVERALL}
  for q in v['shots']:q.update(observation='synthetic fixture review',checks={k:'pass' for k in REVIEW_SHOT})
  for q in v['places']:
   q.update(observation='fixture place coverage',checks={k:'pass' for k in WORLD_REVIEW})
   f=next(s['start'] for s in self.m['shots'] if s['place']==q['id'])
   q['reference_comparisons']=[dict(reference_id='TEST-ONLY',source_video_sha256='b'*64,source_frame=181,source_time_ms=6000,source_size=[1080,1920],before_source_rgb_sha256='c'*64,after_source_rgb_sha256='c'*64,render_frame=f,render_size=[270,480],render_frame_rgb_sha256=ev['actual_frame_rgb_sha256'][str(f)],render_media_sha256='a'*64,private_comparison_sha256='d'*64,before_observation='test exact source pose and warm shadow',observations={k:'synthetic paired-frame observation '+k for k in REFERENCE_FIELDS},decision='pass')]
  return ev,bd,v
 def test_complete_explicit_review_test_only(self):
  ev,bd,v=self._complete_test_review();r=Report();validate_review(self.m,v,bd,ev,r);self.assertFalse(r.errors,r.obj())
 def test_legacy_review_named_pass_without_reference_fails(self):
  ev,bd,v=self._complete_test_review();v['version']='cinematic-review/1';del v['change_scope']
  for q in v['places']:del q['reference_comparisons']
  r=Report();validate_review(self.m,v,bd,ev,r);self.assertTrue({'REVIEW_HASH','REVIEW_SCOPE','REFERENCE_COMPARISON'}<=codes(r))
 def test_reference_review_binds_actual_matching_frames(self):
  ev,bd,v=self._complete_test_review()
  for key,bad in [('render_frame_rgb_sha256','f'*64),('after_source_rgb_sha256','e'*64),('source_size',[1920,1080]),('render_frame',99999),('private_comparison_sha256',''),('source_time_ms',None),('render_media_sha256','e'*64)]:
   x=copy.deepcopy(v);x['places'][0]['reference_comparisons'][0][key]=bad;r=Report();validate_review(self.m,x,bd,ev,r);self.assertIn('REFERENCE_COMPARISON',codes(r),key)
  x=copy.deepcopy(v);x['places'][0]['reference_comparisons'][0]['observations']['camera']='PASS';r=Report();validate_review(self.m,x,bd,ev,r);self.assertIn('REFERENCE_COMPARISON',codes(r))
 def test_visible_minor_actor_intersection_not_hard_collision(self):
  # Two actors can overlap a little at an internal frame. No camera/world waiver.
  q=next(x for x in self.t['samples'] if 20<x['frame']<35);a=q['entities']['actor-one'];b=q['entities']['actor-two']
  b['pos']=[a['pos'][0]+.35,a['pos'][1],a['pos'][2]]
  b['bbox']=[.49,.2,.76,.7]
  self.assertFalse(evaluate(self.m,self.w,self.t).errors)
  q['camera_collision']=True;q['camera_collision_detail'].update(blocked=True,reason='mesh_sphere_clearance')
  self.assertIn('CAMERA_COLLISION',codes(evaluate(self.m,self.w,self.t)))
 def test_secondary_actor_already_enters_at_story_cut(self):
  # The secondary actor is simply present/active at the next cue. No extra door/travel route.
  shot=self.m['shots'][1];f=shot['start'];eid='actor-two';event=dict(id='actor-already-at-scene',entity=eid,kind='enter',word=shot['transition']['word'],frame=f,why='intentional stylized omission of secondary actor exit and walk')
  self.m['events'].append(event);at(self.m['beats'],f)['events'].append(event['id']);shot['transition']['reason']='state_event'
  for q in self.t['samples']:
   if q['frame']<f:q['entities'][eid].update(active=False,visible=False,head_visible=False,head_bbox=None,bbox=None)
  r=evaluate(self.m,self.w,self.t);self.assertFalse(r.errors,r.obj())
  del self.m['events'][:];at(self.m['beats'],f)['events']=[];shot['transition']['reason']='reaction'
  r=evaluate(self.m,self.w,self.t);self.assertIn('STATE_POP',codes(r))
 def test_short_ray_boolean_without_actual_volume_proof_fails(self):
  del self.t['samples'][0]['camera_collision_detail'];self.assertIn('COLLISION_PROOF_VERSION',codes(evaluate(self.m,self.w,self.t)))
 def test_context_collision_cannot_disable_on_player_wide(self):
  self.t['samples'][0]['camera_collision_detail']['context_required']=False
  self.assertIn('COLLISION_PROOF_VERSION',codes(evaluate(self.m,self.w,self.t)))
 def test_old_world_pano_short_ray_boolean_fails(self):
  world=world_fixture(self.m,self.t);del world['panoramas'][0]['camera_collision_detail']
  self.assertIn('WORLD_COLLISION_PROOF',codes(verify_world(self.m,world,'.',Report(),verify_images=False,allow_fixture=True)))
 def test_missing_real_world_precedent_fails(self):
  del self.m['places'][0]['environment']['precedents'];self.assertIn('REAL_WORLD_PRECEDENT',codes(validate_plan(self.m,self.w)))
 def test_precedent_not_geometry_mapped_fails(self):
  self.m['places'][0]['environment']['precedents'][0]['decisions'][0]['objects']=['unbuilt-reference']
  self.assertIn('PRECEDENT_MAPPING',codes(validate_plan(self.m,self.w)))
 def test_world_complete_synthetic_proof(self):
  world=world_fixture(self.m,self.t);r=verify_world(self.m,world,'.',Report(),verify_images=False,allow_fixture=True);self.assertFalse(r.errors,r.obj())
 def test_world_isolated_block_and_flat_background(self):
  world=world_fixture(self.m,self.t)
  for q in world['panoramas']:
   for c in q['context']:
    if c['role'] in ('horizon','vegetation'):c['visible']=False
    if c['role']=='building':c['depth_studs']=4;c['bbox']=[.46,.40,.54,.60]
  r=verify_world(self.m,world,'.',Report(),verify_images=False,allow_fixture=True);self.assertIn('WORLD_EMPTY_BACKGROUND',codes(r));self.assertIn('WORLD_FEATURE_VISIBLE',codes(r))
 def test_world_disconnected_path(self):
  self.m['places'][0]['environment']['connections']=[]
  self.assertIn('WORLD_DISCONNECTED',codes(validate_plan(self.m,self.w)))
 def test_world_panoramas_same_direction_fail(self):
  world=world_fixture(self.m,self.t)
  for q in world['panoramas']:
   q['camera']['forward']=[1,0,0]
  r=verify_world(self.m,world,'.',Report(),verify_images=False,allow_fixture=True);self.assertIn('WORLD_SWEEP',codes(r))
 def test_actual_story_empty_context(self):
  for q in self.t['samples']:
   for c in q['context']:
    if c['role'] not in ('terrain','path'):c['visible']=False
  self.assertIn('WORLD_STORY_WIDE_EMPTY',codes(evaluate(self.m,self.w,self.t)))
if __name__=='__main__':unittest.main()
