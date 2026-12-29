"""Gate CLI: plan -> actual media+telemetry -> explicit visual review -> authorization.
Production never accepts a PASS string or in-progress run. Source checkout, all exact artifact
hashes, actual metric recomputation and complete review are required.
"""
import argparse,os,sys,json,pathlib,subprocess,shutil
from gate import *
from media import actual_media,make_sheets
from world_gate import verify_world
from captions import verify as verify_captions
from prop_policy import verify_prop_evidence
from reference_review import REVIEW_VERSION,scope_template,pair_template,verify_scope,verify_pairs
REVIEW_SHOT=['three_actual_frames','motion_between_frames','scene_story_action','camera_route_cut','face_subject_visibility','contact_collision','state_continuity','asset_color_depth','physical_prop_source_and_semantics']
WORLD_REVIEW=['actual_environment_only_views','terrain_horizon_biome','connected_paths_zones','foreground_midground_background','no_isolated_empty_backdrop','licensed_asset_variation','real_world_precedent_link_and_mapping','story_wide_and_camera_route','physical_prop_inventory_and_online_license']
REVIEW_OVERALL=['watched_every_frame_in_sequence','opening_strip','whole_video_rhythm','camera_diversity','environment_diversity','word_sync','audio_caption','all_issues_resolved','every_physical_prop_is_actual_online_model']
def git_commit(root):
 return subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
def source_binding(m,root):
 root=pathlib.Path(root).resolve();files={}
 if m['adapter'] not in m['source_files']:raise ValueError('Exact episode adapter must be part of source_files')
 for name in m['source_files']:
  f=(root/name).resolve()
  if root not in f.parents or not f.is_file() or f.is_symlink():raise ValueError('Missing/outside source '+name)
  # Bind actual committed source; no uncommitted builder or shadow adapter.
  rel=str(f.relative_to(root))
  subprocess.run(['git','-C',str(root),'ls-files','--error-unmatch',rel],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  committed=subprocess.check_output(['git','-C',str(root),'show','HEAD:'+rel])
  if hashlib.sha256(committed).hexdigest()!=sha(f):raise ValueError('Source differs from frozen checkout: '+rel)
  files[rel]=sha(f)
 return {'commit':git_commit(root),'files':files,'digest':digest(files)}
def bind(m,paths,source_root):
 return {'files':{k:sha(paths[k]) for k in ('manifest','words','telemetry','preview','execution','world','captions')},'source':source_binding(m,source_root)}
def verify_execution(m,t,x,bind_,preview_run,r):
 required={'kind':'actual-blender-animatic','source_commit':bind_['source']['commit'],'renderer':'BLENDER_EEVEE_NEXT','frames':m['frames'],'fps':24,'size':[270,480],'manifest_sha256':bind_['files']['manifest'],'words_sha256':bind_['files']['words'],'telemetry_sha256':bind_['files']['telemetry'],'world_sha256':bind_['files']['world'],'captions_sha256':bind_['files']['captions'],'preview_sha256':bind_['files']['preview']}
 for k,v in required.items():
  if x.get(k)!=v:r.bad('EXECUTION_BIND',k,'actual render execution receipt mismatch')
 if t.get('source_commit')!=required['source_commit']:r.bad('SOURCE_COMMIT','telemetry','scene capture and frozen source commit differ')
 if preview_run and str(x.get('github_run_id'))!=str(preview_run):r.bad('PREVIEW_RUN','execution','preview execution does not belong to verified successful run')
 if not text(x.get('blender')) or not isinstance(x.get('voice_sha256'),str) or len(x['voice_sha256'])!=64:r.bad('EXECUTION_PROOF','execution','missing renderer or authorized voice content hash')
def all_checks(m,w,t,x,binding,paths,preview_run,out):
 r=validate_plan(m,w);validate_telemetry(m,w,t,r)
 verify_execution(m,t,x,binding,preview_run,r)
 if not verify_captions(w,paths['captions']):r.bad('CAPTION_CLOCK','captions','every original spoken word exactly once at actual word timestamps')
 actual_media(m,paths['preview'],r,evidence_dir=out)
 world=load(paths['world'])
 if world.get('source_commit')!=binding['source']['commit']:r.bad('WORLD_SOURCE','world','actual panorama scene must use frozen same source')
 verify_world(m,world,pathlib.Path(paths['world']).parent,r)
 return r
def review_template(m,binding,evidence):
 return {'version':REVIEW_VERSION,'change_scope':scope_template(),'binding_digest':digest(binding),'evidence_digest':digest(evidence),'reviewer':'','authority':'pending','overall':{k:'pending' for k in REVIEW_OVERALL},'shots':[{'id':s['id'],'frames':[s['start'],(s['start']+s['end'])//2,s['end']],'checks':{k:'pending' for k in REVIEW_SHOT},'observation':''} for s in m['shots']],'exceptions':[{'id':e['id'],'status':'pending','observation':''} for e in m['exceptions']],'places':[{'id':p['id'],'panoramas':[q['id'] for q in p['environment']['panoramas']],'checks':{k:'pending' for k in WORLD_REVIEW},'reference_comparisons':[pair_template()],'observation':''} for p in m['places']],'approval':'pending'}
def validate_review(m,review,binding,evidence,r):
 if review.get('version')!=REVIEW_VERSION or review.get('binding_digest')!=digest(binding) or review.get('evidence_digest')!=digest(evidence):r.bad('REVIEW_HASH','review','review stale or not bound to actual same artifact/evidence')
 if review.get('approval')!='approved' or review.get('authority') not in ('owner','authorized_self') or not text(review.get('reviewer')):
  r.bad('REVIEW_AUTHORITY','review','explicit owner or user-authorized self-review required; no default PASS')
 if any(review.get('overall',{}).get(k)!='pass' for k in REVIEW_OVERALL):r.bad('REVIEW_WHOLE','review','must watch actual complete animatic and verify every named check')
 verify_scope(review,r)
 seen=set();actual=set(evidence['actual_frame_numbers']);rows=review.get('shots',[])
 if not isinstance(rows,list):r.bad('REVIEW_SHOTS','review','complete explicit shot review required');return
 by=idx(m['shots'])
 for q in rows:
  sid=q.get('id')
  if sid not in by or sid in seen:r.bad('REVIEW_SHOTS',sid,'one review per actual physical shot');continue
  seen.add(sid);s=by[sid];expected=[s['start'],(s['start']+s['end'])//2,s['end']]
  if q.get('frames')!=expected or not set(expected)<=actual or any(q.get('checks',{}).get(k)!='pass' for k in REVIEW_SHOT) or not text(q.get('observation')):
   r.bad('REVIEW_SHOT',sid,'three actual frames + all visual checks + specific observation required')
 if set(by)!=seen:r.bad('REVIEW_SHOTS','review','not all physical shots reviewed')
 pr={e.get('id'):e for e in review.get('places',[])}
 for p in m['places']:
  q=pr.get(p['id'],{})
  if q.get('panoramas')!=[x['id'] for x in p['environment']['panoramas']] or any(q.get('checks',{}).get(k)!='pass' for k in WORLD_REVIEW) or not text(q.get('observation')):r.bad('REVIEW_WORLD',p['id'],'review actual no-actor coverage and story route, not only golden hero angle')
  allowed={f for f in actual if any(x['place']==p['id'] and x['start']<=f<=x['end'] for x in m['shots'])}
  verify_pairs(p['id'],q.get('reference_comparisons'),evidence.get('actual_frame_rgb_sha256',{}),allowed,binding.get('files',{}).get('preview'),PREVIEW,r)
 er={e.get('id'):e for e in review.get('exceptions',[])}
 for e in m['exceptions']:
  item=er.get(e['id'],{})
  if item.get('status')!='approved' or not text(item.get('observation')) or not set(e['evidence_frames'])<=actual:r.bad('REVIEW_EXCEPTION',e['id'],'exception requires explicit reviewed real frames, not blanket waiver')
def args():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='mode',required=True)
 s=sub.add_parser('plan');s.add_argument('--manifest',required=True);s.add_argument('--words',required=True);s.add_argument('--out',required=True)
 for mode in ('inspect','authorize','guard'):
  s=sub.add_parser(mode)
  for k in ('manifest','words','telemetry','preview','execution','world','captions','source-root','out'):s.add_argument('--'+k,required=True)
  s.add_argument('--preview-run')
  if mode in ('authorize','guard'):s.add_argument('--review',required=True)
  if mode=='guard':s.add_argument('--receipt',required=True)
 return p.parse_args()
def main():
 a=args();out=pathlib.Path(a.out);out.mkdir(parents=True,exist_ok=True)
 try:
  m=load(a.manifest);w=load(a.words)
  if a.mode=='plan':r=validate_plan(m,w);write(out/'plan-report.json',r.obj());print(json.dumps(r.obj(),ensure_ascii=False));return 0 if not r.errors else 2
  paths={k:getattr(a,k) for k in ('manifest','words','telemetry','preview','execution','world','captions')}
  t=load(a.telemetry);x=load(a.execution);binding=bind(m,paths,a.source_root)
  if a.mode=='guard':
   # Gate artifact must be produced by successful same-workflow authorize dependency.
   receipt=load(a.receipt);review=load(a.review)
   if not (receipt.get('kind')=='authorized-native-v1' and receipt.get('status')=='PASS' and receipt.get('policy_version')==VERSION and receipt.get('binding')==binding and receipt.get('review_sha256')==sha(a.review) and receipt.get('report',{}).get('pass') is True and not receipt.get('report',{}).get('errors') and t.get('producer')=='blender-evaluated-v1' and review.get('approval')=='approved'):
    raise ValueError('Native render blocked: missing/invalid/stale actual gate receipt')
   rr=Report();validate_review(m,review,binding,receipt.get('evidence',{}),rr)
   if rr.errors:raise ValueError('Native render blocked: missing or invalid actual reference-comparison review')
   if a.preview_run and str(receipt.get('preview_run'))!=str(a.preview_run):raise ValueError('Native render blocked: wrong preview run')
   pp=verify_prop_evidence(m,t.get('prop_proof'),'animatic',range(1,m['frames']+1),Report())
   if pp.errors:raise ValueError('Native render blocked: mandatory imported physical prop evidence missing')
   wr=verify_world(m,load(a.world),pathlib.Path(a.world).parent,Report())
   if wr.errors:raise ValueError('Native render blocked: world panorama evidence missing/stale')
   if not verify_captions(w,a.captions):raise ValueError('Native render blocked: caption clock changed')
   print('NATIVE_GATE_VERIFIED',digest(binding));return 0
  r=all_checks(m,w,t,x,binding,paths,a.preview_run,out/'evidence')
  evidence=load(out/'evidence/evidence.json') if (out/'evidence/evidence.json').is_file() else {}
  if not evidence:r.bad('EVIDENCE','preview','no actual contact/opening/cue sheets generated')
  if a.mode=='inspect':
   if evidence:write(out/'review-template.json',review_template(m,binding,evidence))
  elif a.mode=='authorize':
   if not a.preview_run:r.bad('RUN_PROOF','authorize','verified completed GitHub preview run ID required for native CI')
   review=load(a.review)
   if evidence:validate_review(m,review,binding,evidence,r)
   if not r.errors:
    receipt={'kind':'authorized-native-v1','status':'PASS','policy_version':VERSION,'preview_run':str(a.preview_run),'binding':binding,'review_sha256':sha(a.review),'report':r.obj(),'evidence':evidence,'gate_run_id':os.environ.get('GITHUB_RUN_ID')}
    write(out/'native-receipt.json',receipt)
  write(out/'gate-report.json',r.obj());print(json.dumps(r.obj(),ensure_ascii=False));return 0 if not r.errors else 2
 except Exception as e:
  write(out/'gate-error.json',{'pass':False,'error':type(e).__name__,'message':str(e)})
  print('CINEMATIC_GATE_BLOCKED',type(e).__name__,str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
