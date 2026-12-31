"""Actual A clean-reopen defect: repeated pack on same generated blank-file image clears pack.
Repair original native binder state images precisely once; no actor pose/rig/map or camera edits.
"""
from pathlib import Path
import bpy as b,sys,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[1];repo=R/'repo';P=R/'episode/SCENE01-recovery'
sys.path[:0]=[str(repo/'scripts'),str(repo/'lab/v2')]
import stage as st,face
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
panel=face.open_panel(repo/'out/face')
b.ops.wm.open_mainfile(filepath=str(P/'FIRSTWORD-SCENE01-native-A.blend'),use_scripts=False)
S=next(s for s in b.data.scenes if s.name.startswith('FIRSTWORD | SCENE01 recovery'));b.context.window.scene=S
S.name='FIRSTWORD | SCENE01 recovery B'
st.S=S;st.A=b.data.objects['DAD | R6']
old=json.load(open(P/'scene-A-native-misc-track.json'))['tracks']
roles=list(old)
face.tracks={r:[(v['first'],v['native_misc_index']) for v in tr] for r,tr in old.items()}
tex=next((repo/'out/face').rglob('textures/Misc/texture.0001.png')).parent
for role in roles:b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'].active_material_index=0
bind=face.attach((panel[0],panel[1],{i:str(tex/f'texture.{i:04}.png') for i in range(1,141)}))
def node(role):
 h=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'];m=h.data.materials[0];p=m.node_tree.nodes['Principled BSDF'];return next(l.from_node for l in m.node_tree.links if l.to_node==p and l.to_socket.name=='Base Color')
new={r:[] for r in roles};packed=set();proof=[]
for f in sorted(set(v['first'] for tr in old.values() for v in tr)):
 bind(f)
 for role,tr in face.tracks.items():
  idx=next(i for x,i in reversed(tr) if x<=f);im=node(role).image
  if im.name not in packed:
   # Native generated original binder image exactly once. Never call pack again on already packed blank-file images.
   if not im.packed_file:im.pack()
   im.use_fake_user=True;packed.add(im.name)
   ar=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(ar)
   assert im.packed_file and ar.size==384*384*4 and ar.reshape(-1,4)[:,:3].std()>.02,(role,idx,im.name)
   proof.append({'role':role,'native_misc_index':idx,'actual_image':im.name,'packed':True,'rgba_sha256':hashlib.sha256(ar.tobytes()).hexdigest()})
  if not new[role] or new[role][-1]['native_misc_index']!=idx:new[role].append({'first':f,'native_misc_index':idx,'actual_packed_image':im.name,'source_atlas_sha256':sha(tex/f'texture.{idx:04}.png')})
bind(0)
for role in roles:
 nt=b.data.objects['R6 | Head' if role=='Dad' else role+' | Head'].data.materials[0].node_tree; active=node(role)
 for n in list(nt.nodes):
  if n!=active and n.type=='TEX_IMAGE' and n.image and ' Misc ' in n.image.name:nt.nodes.remove(n)
oldbad=[]
for im in list(b.data.images):
 if ' Misc ' in im.name and im.name not in packed and not im.packed_file and len(im.pixels)==0:
  oldbad.append(im.name);im.use_fake_user=False;b.data.images.remove(im,do_unlink=True)
s={'original_binder_sha256':sha(repo/'lab/v2/face.py'),'tracks':new,'actual_native_dad_bones':list(st.A.data.bones.keys()),'root_ids':{r:'DAD | R6' if r=='Dad' else r for r in roles}}
(P/'scene-B-native-misc-track.json').write_text(json.dumps(s,indent=2))
(P/'scene-B-misc-pack-fix.json').write_text(json.dumps({'A_previous_native_sha256':sha(P/'FIRSTWORD-SCENE01-native-A.blend'),'actual_repair':'Original binder-generated images packed exactly once; remove only unused broken previous native Misc image nodes. No face geometry or rig changes.','packed_states_before_save':proof,'removed_empty_previous_images':oldbad,'same_camera_native_tracks':True,'same_prop_native_tracks':True,'same_t1':True},indent=2))
# Inherited actual camera, source contacts, map raw rest. No edit to those data.
import shutil
for n in ['map-preservation','camera-solve','native-prop-track']:shutil.copy2(P/f'scene-A-{n}.json',P/f'scene-B-{n}.json')
rec=json.load(open(P/'scene-A-build-record.json'));rec['actual_scene_name']=S.name;rec['source_actor_hold_native_misc']=new;rec['repair_inherited_A_camera_props']=True;rec['actual_misc_fix_record']='scene-B-misc-pack-fix.json';(P/'scene-B-build-record.json').write_text(json.dumps(rec,indent=2))
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(P/'FIRSTWORD-SCENE01-native-B.blend'),compress=True)
print('NATIVE B exact Misc repair saved',len(packed),oldbad)
