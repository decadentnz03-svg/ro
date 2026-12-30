"""Native current whole scene clean-reopen render; original packed Misc switch per source ordinal only. No source pixels/audio or substitute face layers."""
import bpy as b,sys,hashlib,json
from pathlib import Path
O=Path(__file__).parent;R=O.parents[1];F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();args=sys.argv[sys.argv.index('--')+1:];tag=args[0];ordinals=[int(v) for v in args[1:]];assert all(0<=q<=368 for q in ordinals) and ordinals
S=b.context.scene;assert S['WH_source_fps']==60 and S.frame_end==369 and S['WH_source_ordinal_offset']==1;assert S['WH_recovery_actual_start_receipt']==h(R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json');assert (O/'evidence'/f'private-native-{tag}-backup-confirmed.json').exists();backup=json.load(open(O/'evidence'/f'private-native-{tag}-backup-confirmed.json'));assert backup['native_sha256']==h(F) and backup['actual_private_backup_confirmed']
roles=['Dad','Jax','Brother','Mom','EdgeMover'];tracks=json.loads(S['WH_source_misc_existing_tracks']);nodes={}
for n in roles:
 head=b.data.objects['R6 | Head' if n=='Dad' else n+' | Head'];ns=[q for m in head.data.materials if m and m.use_nodes for q in m.node_tree.nodes if q.type=='TEX_IMAGE' and q.image and q.image.name.startswith(n+' Misc ')];assert len(ns)==1,(n,len(ns));nodes[n]=ns[0]
for name in ('Dad Misc 116','Jax Misc 47','Jax Misc 32','Brother Misc 32','Mom Misc 59','Mom Misc 115','EdgeMover Misc 47'):
 im=b.data.images.get(name);assert im and im.packed_file and im.use_fake_user,name
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=8;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';dest=O/'render'/tag;dest.mkdir(exist_ok=True);rows=[]
for n in ordinals:
 p=dest/f'f{n:04d}.png'
 if p.exists():print('EXISTING ACTUAL preserved',n,h(p),flush=True);continue
 S.frame_set(n+1)
 switch={}
 for role,track in tracks.items():
  i=max(int(k) for k in track if int(k)<=n);face=track[str(i)];name=f'{role} Misc {face}';nodes[role].image=b.data.images[name];switch[role]=face
 b.context.view_layer.update();S.render.filepath=str(p);b.ops.render.render(write_still=True);assert p.exists();rows.append({'ordinal':n,'source_pts':n*256,'native_actual_sha256':h(p),'actual_existing_Misc_values':switch,'native_active_scene_camera':S.camera.name});print('ACTUAL NATIVE WHOLE SCENE1',tag,n,h(p),flush=True)
(O/'evidence'/f'{tag}-native-render-run-{ordinals[0]:04d}-{ordinals[-1]:04d}.json').write_text(json.dumps({'actual_native_checkpoint_sha256':h(F),'frames':rows,'output_size':[360,640],'fps':'60/1','actual_scene_shadows':bool(S.eevee.use_shadows),'actual_source_silent':True},indent=2));print('ACTUAL source whole scene native render requested complete',tag,len(rows),flush=True)
