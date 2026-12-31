"""PUBLIC SAFE DOCS COPY: supply exact authorized private source and true old/new evidence locally. No source/rig/native binary shipped; no formal approval represented."""
"""Ingest actual completed uniform R5c GitHub derived artifact into private exact-source QA.
This never uses the old cloud native file as the remote scene, never synthesizes raw
frames, never creates independent approval. Source and comparison media stay private.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from fractions import Fraction
import sys,argparse,zipfile,hashlib,json,subprocess,shutil
E=Path(__file__).resolve().parents[1];N=E/'scene001';sys.path.insert(0,str(E/'qa-scene-v2'));import check_scene_ledger as g
SOURCE='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133';DOCS='8f981306304be573176a10a0e6c3d4122ad6e62adbd5ee1ce988a753dfab4c18';CLOUD_OLD='55665150591aa55ba83314c07757c81df401985bf60da5b52bbc5cbc52b6e963'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rgbhash(im):return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n');return p
def ev(p):return {'path':str(Path(p).relative_to(E)),'sha256':sha(p)}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--artifact',required=True,type=Path);p.add_argument('--run-id',required=True);p.add_argument('--run-commit',required=True);a=p.parse_args();assert a.run_id.isdigit() and len(a.run_commit)==40
 O=N/f'qa-GITHUB-R5c-{a.run_id}';assert not O.exists(),'Fresh private QA output required';O.mkdir();A=O/'remote-derived-artifact';D=O/'actual-decoded-pairs';A.mkdir();D.mkdir()
 names={'Agent2-SUPERHERO-SCENE001-GITHUB-R5c-lossless.mp4','Agent2-SUPERHERO-SCENE001-GITHUB-R5c-CANDIDATE.mp4','actual-native-world-track.json','actual-framehash-manifest.json','actual-github-full-scene-candidate.json'}
 if a.artifact.is_file():
  with zipfile.ZipFile(a.artifact) as z:
   files=[n for n in z.namelist() if not n.endswith('/')];assert len(files)==5 and {Path(n).name for n in files}==names
   for n in files:(A/Path(n).name).write_bytes(z.read(n))
 else:
  assert {x.name for x in a.artifact.iterdir() if x.is_file()}==names
  for n in names:shutil.copy2(a.artifact/n,A/n)
 recfile=A/'actual-github-full-scene-candidate.json';r=read(recfile);scope=r['scope'];actual=scope['actual_github'];assert actual['GITHUB_RUN_ID']==a.run_id and actual['GITHUB_SHA']==a.run_commit and scope['type']=='GITHUB_ACTIONS_TECHNICAL_FULL_SCENE_CANDIDATE' and scope['scope_range']==[0,101] and scope['docs_manifest_sha256']==DOCS and scope['source_identity_sha256']==SOURCE
 assert scope['formal_qa_pass'] is False and scope['formal_production_start'] is False and r['source_visual_qa_pending'] and r['whole_scene_source_qa_pass'] is False and not r['mixed_cloud_pixels'] and r['no_raw_source_or_native_artifact'] and not r['same_native_binary_claim'];assert r['all16_original_rig_fingerprint_equal'] and r['actual_current_required_misc_clean_reopen'] and r['world_f77_numeric_equivalent'] and r['historical_cloud_candidate_native_sha256']==CLOUD_OLD
 action=r['source_head_yaw_R5c'];assert action['actual_changed_ordinals']==list(range(59,64)) and action['only_euler_z_channel'] and action['all_other_objects_transforms_and_visibility_unchanged_all102'] and action['all_other_frames_all_objects_unchanged']
 for key in ['full_lossless_master','derived_preview','framehash_manifest','actual_world_track']:
  q=A/r[key]['file'];assert q.is_file() and sha(q)==r[key]['sha256'],key
 m=read(A/r['framehash_manifest']['file']);ww=read(A/r['actual_world_track']['file']);world=ww['rows'];rr=r['fresh_native_sha256'];assert rr!=CLOUD_OLD and rr==ww['actual_native_sha256']==m['actual_native_sha256'] and m['source_identity_sha256']==SOURCE and m['decoded_master_rgb_exact_all'] and m['cuts']==[16,29,54,67,85] and len(world)==len(m['rows'])==102
 plan=read(N/'restored-historic-source-plan.json');assert plan['old_source_hash']==SOURCE and plan['scene']=='SUPERHERO-SCENE001' and plan['first']==0 and plan['last']==101 and len(plan['shots'])==6
 assert sha(E/'input/SUPERHERO.mp4')==SOURCE;Q=E/'input/scene001-context';ctx=read(Q/'scene001-source-context-exact-manifest.json');assert ctx['source_sha256']==SOURCE and sha(Q/'scene001-source-context-exact-manifest.json')=='4ab0f6450ad1f2e090aa6225806f6c5ed0c2b1e50e7a11ceed1cda458739ea69';pts=read(E/'source-spec/pts-manifest.json')['frames']
 master=A/r['full_lossless_master']['file'];preview=A/r['derived_preview']['file'];
 for v in [master,preview]:
  q=g.media_timeline(v);assert not q['has_audio'] and q['size']==(540,960) and q['time_base']==Fraction(1,15360) and q['pts']==[f*512 for f in range(102)]
 assert g.decoded_pixel_hashes(master)==[x['captioned_render_rgb24_sha256'] for x in m['rows']]
 # Every local PNG is genuinely decoded from remote lossless RGB; do not claim original remote PNG bytes if re-encoded.
 dec=subprocess.Popen(['ffmpeg','-v','error','-threads','2','-i',str(master),'-map','0:v:0','-an','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE);sz=540*960*3;rows=[]
 for f in range(102):
  x=m['rows'][f];v=world[f];assert x['ordinal']==v['ordinal']==f and x['source_pts']==v['pts']==pts[f]['pts'] and x['native_raw_png_sha256']==v['native_raw_frame_sha256'] and x['actual_native_sha256']==v['scene_native_sha256']==rr
  assert hashlib.sha256(json.dumps(v,indent=2).encode()).hexdigest()==x['native_world_json_sha256'],('actual remote world row SHA',f)
  rgb=dec.stdout.read(sz);assert len(rgb)==sz and hashlib.sha256(rgb).hexdigest()==x['captioned_render_rgb24_sha256'];rend=D/f'f{f:04d}.png';Image.frombytes('RGB',(540,960),rgb).save(rend);assert rgbhash(Image.open(rend))==x['captioned_render_rgb24_sha256']
  y=ctx['rows'][f];src=E/y['source']['path'];assert y['ordinal']==f and y['source_pts']==x['source_pts'] and sha(src)==y['source']['sha256'];pair=D/f'pair-f{f:04d}.png';g.compose_rgb(src,rend).save(pair);sid=next(z['id'] for z in plan['shots'] if z['first']<=f<=z['last'])
  rows.append({'ordinal':f,'shot_id':sid,'source_pts':pts[f]['pts'],'source_elapsed':pts[f]['elapsed'],'render_elapsed':pts[f]['elapsed'],'source':ev(src),'render':ev(rend),'paired_view':ev(pair),'remote_actual_native_raw_png_sha256':x['native_raw_png_sha256'],'remote_actual_render_png_sha256':x['captioned_render_png_sha256'],'remote_actual_render_rgb24_sha256':x['captioned_render_rgb24_sha256'],'remote_actual_world_json_sha256':x['native_world_json_sha256']})
 assert not dec.stdout.read(1) and dec.wait()==0
 # Actual world/physical states; source visual acceptance is independent.
 for f in range(79,102):
  pi=world[f]['piano'];assert abs(pi['root_world_xyz'][2])<1e-4 and min(pi['main_foot_z'].values())>=-.003 and pi['physical_clearance_hero_y']>0,f
  if f>=90:
   fr=[v['min_z'] for n,v in pi['main_named_meshes'].items() if 'FRAGMENT' in n and v['visible']];assert not fr or min(fr)>=-.002,f
 for f in range(93,102):
  c=world[f]['cash'];assert c['actual_close_upper_plane_ray_count']>0 and c['actual_min_abs_physical_surface_ray_gap']<.025,f
 pairs=save(O/'scene001-exact-pairs.json',{'source_sha256':SOURCE,'scene_id':plan['scene'],'version':'V1','remote_actual_native_sha256':rr,'rows':rows,'local_render_container':'Actual exact decoded remote lossless RGB, local PNG compression may differ; remote original PNG hash independently recorded.'});worldfile=save(O/'scene001-actual-native-world-track.json',{'source_sha256':SOURCE,'scene_id':plan['scene'],'version':'V1','native_scene_sha256':rr,'remote_attestation':ev(recfile),'rows':world})
 def clip(name,pattern,first,n,rate='30'):
  out=O/name;subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-framerate',rate,'-start_number',str(first),'-i',str(D/pattern),'-frames:v',str(n),'-an','-c:v','libx264rgb','-threads','2','-preset','ultrafast','-crf','0','-pix_fmt','rgb24','-video_track_timescale','60000','-fps_mode','passthrough',str(out)],check=True);q=g.media_timeline(out);assert not q['has_audio'] and len(q['pts'])==n and q['elapsed']==[i/Fraction(rate) for i in range(n)];assert g.decoded_pixel_hashes(out)==[rgbhash(Image.open(D/(pattern%f))) for f in range(first,first+n)];return out
 normal=clip('scene001-source-native-exact-normal.mp4','pair-f%04d.png',0,102);quarter=clip('scene001-source-native-exact-quarter.mp4','pair-f%04d.png',0,102,'15/2')
 shot_files={};cut_files={}
 for s in plan['shots']:
  first,last=s['first'],s['last'];sp=save(O/(s['id']+'-pairs.json'),{'source_sha256':SOURCE,'shot_id':s['id'],'version':'V1','rows':rows[first:last+1]});mv=clip(s['id']+'-actual-motion.mp4','pair-f%04d.png',first,last-first+1);misc=[]
  for role in s['cast_variants']:
   step=[]
   for f in range(first,last+1):
    name=world[f]['actor_samples'][role]['misc'];tid=int(name.split(' Misc ')[-1].split('.')[0]);
    if not step or step[-1]['texture_id']!=tid:step.append({'ordinal':f,'texture_id':tid,'active_native_packed_image':name})
   misc.append({'cast_variant':role,'binding':{'channel':'misc_fx','object':'Misc','material':'MT_Misc'},'other_expression_layers':False,'switches':step})
  mf=save(O/(s['id']+'-native-Misc.json'),{'shot_id':s['id'],'version':'V1','actors':misc,'physical_static_portrait_texture':world[first]['portrait']['texture']});shot_files[s['id']]={'pairs':ev(sp),'motion':ev(mv),'misc':ev(mf)}
 for l,rh in zip(plan['shots'][:5],plan['shots'][1:6]):
  a1=list(range(l['last']-3,l['last']+1));a2=list(range(rh['first'],rh['first']+4));fref=lambda rr:[{'ordinal':f,'source_sha256':rows[f]['source']['sha256'],'render_sha256':rows[f]['render']['sha256']} for f in rr];cf=save(O/(l['id']+'-to-'+rh['id']+'-cut.json'),{'left_shot':l['id'],'right_shot':rh['id'],'version':'V1','before':fref(a1),'after':fref(a2)});cut_files[rh['id']]=ev(cf)
 samples={str(f):{k:world[f][k] for k in ['actor_samples','piano','cash','portrait','actual_native_placard_grips','actual_source_dust_world','global_shadows']} for f in [0,15,54,55,59,60,61,62,63,64,66,67,76,77,78,79,84,85,87,88,92,93,94,101]};contact=save(O/'critical-actual-native-contact-samples.json',{'source_sha256':SOURCE,'scene_id':plan['scene'],'remote_actual_native_sha256':rr,'actual_world':ev(worldfile),'samples':samples,'notes':'Actual numeric source causal witness, not independent visual approval.'})
 # Same-source pre/post head defect proof, old private actual raw/cloud world hashes vs exact new GH decode.
 B=E/'historic-R5b/actual-head-before';issue=[];F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15);headboard=Image.new('RGB',(5*210,3*265),(30,34,42));draw=ImageDraw.Draw(headboard)
 for i,f in enumerate(range(59,64)):
  old=B/f'raw-f{f:04d}.png';ow=B/f'world-f{f:04d}.json';nv=D/f'f{f:04d}.png';src=E/rows[f]['source']['path'];oldworld=read(ow);assert oldworld['native_raw_frame_sha256']==sha(old) and oldworld['scene_native_sha256']==CLOUD_OLD
  issue.append({'ordinal':f,'source_pts':f*512,'source':ev(src),'before_actual_cloud_raw':ev(old),'before_actual_cloud_world':ev(ow),'after_exact_GH_decoded':ev(nv),'after_actual_world_sha256':rows[f]['remote_actual_world_json_sha256'],'before_head_world':oldworld['actor_samples']['Hero']['parts']['Head']['world_matrix'],'after_head_world':world[f]['actor_samples']['Hero']['parts']['Head']['world_matrix']})
  for j,(q,label) in enumerate([(Image.open(src).convert('RGB').resize((540,960),Image.Resampling.LANCZOS),'Exact source'),(Image.open(old).convert('RGB'),'Old actual R5b'),(Image.open(nv).convert('RGB'),'Current actual GH R5c')]):
   im=q.crop((125,235,410,575)).resize((210,245),Image.Resampling.LANCZOS);headboard.paste(im,(i*210,j*265+20));draw.text((i*210+4,j*265+2),f'{label} f{f}',font=F,fill='white')
 hp=O/'actual-head-source-before-after-private.jpg';headboard.save(hp,quality=95);hi=save(O/'source-head-turn-before-after-witness.json',{'issue_id':'SH-REC-SC1-I11','source_sha256':SOURCE,'source_phase':'S004-denial','source_spec':ev(N/'current-source-head-turn-spec-R5c.json'),'remote_head_scope_proof':action,'rows':issue,'actual_board':ev(hp),'visual_review_pending':True})
 for i in range(0,102,6):
  b=Image.new('RGB',(1080,2*342),(30,34,42));draw=ImageDraw.Draw(b)
  for k,f in enumerate(range(i,min(i+6,102))):
   x=k%3*360;y=k//3*342;im=Image.open(D/f'pair-f{f:04d}.png').convert('RGB').resize((360,320),Image.Resampling.LANCZOS);b.paste(im,(x,y+22));draw.text((x+4,y+3),f'Exact source f{f:03d} | actual GitHub R5c',font=F,fill='white')
  b.save(O/f'actual-review-board-{1+i//6:02d}.jpg',quality=93)
 receipt=save(O/'actual-media-ready.json',{'status':'ACTUAL_GITHUB_FULL102_REMOTE_RENDER_MEDIA_VERIFIED_PRIVATE_SOURCE_QA_PENDING','actual_run_id':a.run_id,'actual_run_commit':a.run_commit,'remote_actual_native_sha256':rr,'remote_native_attestation':ev(recfile),'native_scene_binary_available':False,'scene_pairs':ev(pairs),'actual_world':ev(worldfile),'contacts':ev(contact),'full_scene_render':ev(master),'normal_silent_comparison':ev(normal),'slow_comparison':ev(quarter),'preview':ev(preview),'shot_files':shot_files,'cut_files':cut_files,'source_head_turn_issue_witness':ev(hi),'source_rgb_and_output_rgb_checked':True,'exact_count':102,'slow_factor':'4','qa5_and_root_pending':True,'old_cloud_native_receipt_not_current_remote':True})
 print('ACTUAL REMOTE FULL102 PRIVATE SOURCE QA READY',a.run_id,sha(receipt),flush=True)
if __name__=='__main__':main()
