"""Native current whole scene clean-reopen render; original packed Misc switch per source ordinal only. No source pixels/audio or substitute face layers."""
import bpy as b,sys,hashlib,json,time
from pathlib import Path
O=Path(__file__).parent;R=O.parents[1];F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();args=sys.argv[sys.argv.index('--')+1:];tag=args[0];quality=args[1] if len(args)>1 and args[1] in ('high3608','review2704','review3604') else 'high3608';ordinals=[int(v) for v in args[2 if len(args)>1 and args[1]==quality else 1:]];assert all(0<=q<=368 for q in ordinals) and ordinals;outtag=tag if quality=='high3608' else tag+'-'+quality;settings={'high3608':(360,640,8),'review2704':(270,480,4),'review3604':(360,640,4)}[quality]
S=b.context.scene;assert S['WH_source_fps']==60 and S.frame_end==369 and S['WH_source_ordinal_offset']==1;assert S['WH_recovery_actual_start_receipt']==h(R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json');assert (O/'evidence'/f'private-native-{tag}-backup-confirmed.json').exists();backup=json.load(open(O/'evidence'/f'private-native-{tag}-backup-confirmed.json'));assert backup['native_sha256']==h(F) and backup['actual_private_backup_confirmed']
roles=['Dad','Jax','Brother','Mom','EdgeMover'];tracks=json.loads(S['WH_source_misc_existing_tracks']);nodes={}
for n in roles:
 head=b.data.objects['R6 | Head' if n=='Dad' else n+' | Head'];ns=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(n+' Misc ')];assert len(ns)==1,(n,len(ns));nodes[n]=ns[0]
for name in ('Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47'):
 im=b.data.images.get(name);assert im and im.packed_file and im.use_fake_user,name
# Actual current saved production native clean reopen; verify original map base objects and approved body/rig, not only file pin.
S.frame_set(1);b.context.view_layer.update();added=set()
for name in ['WH_SCENE01_ADDITIVE_STAGE','WH_SCENE01_ORIGINAL_NATIVE_CAST','WH_SCENE01_SOURCE_PROPS','WH_SCENE01_SOURCE_VFX_CAPTIONS','WHOLEHOUSE_HERO_PORTABLE_HOME','WHOLEHOUSE_SOURCE_ROAD_COMPONENTS']:
 c=b.data.collections.get(name);assert c,name;added.update(c.all_objects)
base=set(S.objects)-added;assert len(base)==5751,len(base);cache={};actual=[]
for ob in sorted(base,key=lambda x:x.name):
 g=None
 if ob.type=='MESH':
  m=ob.data
  if m.name not in cache:cache[m.name]=hashlib.sha256(str([tuple(round(float(v),6) for v in a.co) for a in m.vertices]).encode()).hexdigest()
  g=cache[m.name]
 actual.append([ob.name,ob.type,[[round(float(x),7) for x in t] for t in ob.matrix_world],g,[x.material.name if x.material else None for x in ob.material_slots],ob.hide_render])
basefp=hashlib.sha256(json.dumps(actual,sort_keys=True).encode()).hexdigest();assert basefp=='eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9',basefp
rig=json.load(open(R/'handoff/cast/native/actual-recovered-native-cast-rig-misc.json'));Dad=b.data.objects['DAD | R6'];assert len(Dad.data.bones)==9
for bb in rig['dad_original_native_rest_and_body']['bones']:
 now=Dad.data.bones[bb['name']];assert bb['parent']==(now.parent.name if now.parent else None) and bb['matrix_local']==[[round(float(v),8) for v in row] for row in now.matrix_local],bb['name']
for bb in rig['dad_original_native_rest_and_body']['bone_bound_body']:
 o=b.data.objects[bb['name']];assert o.parent==Dad and o.parent_bone==bb['parent_bone'] and len(o.data.vertices)==bb['vertices'];assert hashlib.sha256(str([[round(float(q),7) for q in v.co] for v in o.data.vertices]).encode()).hexdigest()==bb['sha256'],bb['name']
for n,parts in rig['other_actual_native_body_fingerprints'].items():
 for old in parts:
  name=old['joint'];j=b.data.objects[n+' '+name];m=b.data.objects[n+' | '+name];q=hashlib.sha256(json.dumps([[round(float(v),7) for v in w.co] for w in m.data.vertices],sort_keys=True,separators=(',',':')).encode()).hexdigest();assert j.parent==b.data.objects[n] and m.parent==j and q==old['mesh_digest'],(n,name)
proof={'actual_native_sha256':h(F),'actual_original_T1_object_count':len(base),'actual_original_T1_geometry_transform_material_fingerprint':basefp,'actual_original_gray_native_Dad_nine_bones_and_body_rest_unchanged':True,'actual_four_native_R6_joint_hierarchy_and_body_geometry_unchanged':True,'actual_existing_Misc_packed_sizes':{x:b.data.images[x].packed_file.size for x in ['Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47']},'native_scene_keyframe_range':[S.frame_start,S.frame_end],'actual_native_clean_reopen_before_render':True};(O/'evidence'/f'{tag}-actual-native-clean-reopen-audit.json').write_text(json.dumps(proof,indent=2));print('ACTUAL NATIVE CLEAN REOPEN BASE/RIG/MISC',tag,basefp,flush=True)
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=settings[2];S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=settings[0];S.render.resolution_y=settings[1];S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';dest=O/'render'/outtag;dest.mkdir(exist_ok=True);rows=[]
sys.path.insert(0,str(O));from capture_actual_native_render_pose import make_reader
read_actual_native_pose=make_reader(S,O,tag)
for n in ordinals:
 p=dest/f'f{n:04d}.png'
 receipt=O/'evidence'/f'{outtag}-actual-render-frame-{n:04d}.json'
 if p.exists() and receipt.exists():
  old=json.load(open(receipt));assert old['actual_native_checkpoint_sha256']==h(F) and old['actual_uniform_quality_mode']==quality and old['frame']['actual_native_sha256']==h(p);rows.append(old['frame']);print('EXISTING ACTUAL frame+motion proven preserved',n,h(p),flush=True);continue
 if p.exists() and not receipt.exists():print('RENDER same source ordinal again because prior actual frame lacks durable per-frame proof',n,flush=True)
 S.frame_set(n+1)
 switch={}
 for role,track in tracks.items():
  i=max(int(k) for k in track if int(k)<=n);face=track[str(i)];name=f'{role} Misc {face}';nodes[role].image=b.data.images[name];switch[role]=face
 b.context.view_layer.update();S.render.filepath=str(p);started=time.perf_counter();b.ops.render.render(write_still=True);duration=time.perf_counter()-started;assert p.exists();record={'ordinal':n,'source_pts':n*256,'actual_native_sha256':h(p),'actual_native_render_seconds':duration,'actual_existing_Misc_values':switch,'native_active_scene_camera':S.camera.name,'actual_native_motion_readback':read_actual_native_pose(n)};rows.append(record);tmp=receipt.with_suffix('.tmp');tmp.write_text(json.dumps({'actual_native_checkpoint_sha256':h(F),'actual_uniform_quality_mode':quality,'actual_render_spp':settings[2],'output_size':[settings[0],settings[1]],'actual_scene_shadows':bool(S.eevee.use_shadows),'actual_source_silent':True,'frame':record},indent=2));tmp.replace(receipt);print('ACTUAL NATIVE WHOLE SCENE1',outtag,n,h(p),flush=True)
(O/'evidence'/f'{outtag}-native-render-run-{ordinals[0]:04d}-{ordinals[-1]:04d}.json').write_text(json.dumps({'actual_native_checkpoint_sha256':h(F),'frames':rows,'output_size':[settings[0],settings[1]],'actual_render_spp':settings[2],'actual_uniform_quality_mode':quality,'fps':'60/1','actual_scene_shadows':bool(S.eevee.use_shadows),'actual_source_silent':True},indent=2));print('ACTUAL source whole scene native render requested complete',tag,len(rows),flush=True)
