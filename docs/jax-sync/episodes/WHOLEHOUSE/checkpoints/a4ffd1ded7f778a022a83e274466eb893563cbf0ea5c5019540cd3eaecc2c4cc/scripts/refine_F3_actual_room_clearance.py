"""Authorized narrow F3 source camera enclosure correction, after exact private F2 restore. No set/wall/rig/pose/prop/light changes."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
assert h(F)=='a8b06295b98d632d45af7345d91b4fbdccb55bb63c5406391280e9626bc9c3cc'
src=json.load(open(O/'evidence/actual-native-action-contact-camera-track-F2.json'));old=json.load(open(O/'evidence/actual-native-action-contact-camera-track-E2.json'));rows=src['actual_rows'];cam=S.camera;cd=cam.data
caps=[o for o in b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS'].objects if o.type=='FONT' and o.name.startswith('WH source native caption')]
def update():b.context.view_layer.update()
def objects(n):
 p=[]
 for name in (['Jax','Brother'] if n<280 else ['Mom']):
  role=b.data.objects[name]
  if n<280:p.extend(o for o in role.children_recursive if o.type=='MESH' and not o.hide_render)
  else:p.extend([b.data.objects['Mom | Head']]+[o for o in role.children_recursive if o.type=='MESH' and 'hair' in o.name.lower() and not o.hide_render])
 if n>=280:p.extend(o for o in b.data.objects['WH actual licensed native pan | FryingPan asset root'].children_recursive if o.type=='MESH' and not o.hide_render)
 return p
def points(n):return [o.matrix_world@V(v) for o in objects(n) for v in o.bound_box]
def bbox(p,loc,q,lens):
 a=[]
 for x in p:
  v=q.inverted()@(x-loc);d=-v.z;a.append((.5+lens/36*640/360*v.x/d,.5-lens/36*v.y/d))
 a=np.asarray(a);return np.array([*a.min(0),*a.max(0)])
def fit(p,loc,q,lens,xy,ht,width):
 center=V(np.mean(np.array(p),axis=0));depth=(center-loc).length;goal=loc+(q@V((0,0,-1)))*depth
 for _ in range(14):
  r=bbox(p,loc,q,lens);c=(r[:2]+r[2:])*.5;d=c-np.asarray(xy);hh=r[3]-r[1];ww=r[2]-r[0];ratio=min(ht/max(hh,.001),width/max(ww,.001));lens=float(np.clip(lens*ratio**.72,11,30));goal+=q@V((float(d[0])*depth*36/lens*360/640,-float(d[1])*depth*36/lens,0));q=(goal-loc).to_track_quat('-Z','Y')
 return q,lens,bbox(p,loc,q,lens)
def center(o):return o.matrix_world@V(np.mean(np.array([list(v) for v in o.bound_box]),axis=0))
def hasrole(o,root):
 while o:
  if o==root:return True
  o=o.parent
 return False
def trace(n):
 dg=b.context.evaluated_depsgraph_get();loc=cam.matrix_world.translation;names=['Jax | Head','Brother | Head'] if n<280 else ['Mom | Head'];res=[]
 for name in names:
  t=b.data.objects[name];p=center(t);v=p-loc;dist=v.length;d=v.normalized();start=loc.copy();hits=[];first=None
  for _ in range(20):
   lim=(p-start).dot(d)
   if lim<=0:break
   hit,w,_,_,o,_=S.ray_cast(dg,start,d,distance=lim+.008)
   if not hit:break
   hits.append({'object':o.name,'visible':not o.hide_render,'distance':float((w-loc).length)})
   if not o.hide_render:first=o;break
   start=w+d*.004
  role=name.split(' |')[0];res.append({'target':name,'actual_first_visible_native_hit':first.name if first else None,'actual_all_ray_hits':hits,'camera_to_target_m':dist,'actual_native_target_role_clear':bool(first and hasrole(first,b.data.objects[role]))})
 return res
def roomlocal(n):return list(b.data.objects['Integrated Living room asset root' if n<280 else 'Integrated Kitchen asset root'].matrix_world.inverted()@cam.location)
pre=[];post=[];anchors={}
for n in [232,253,279,280,310,332]:
 S.frame_set(n+1);update();before=roomlocal(n);hits=trace(n);pre.append({'ordinal':n,'source_pts':n*256,'actual_F2_camera_local':before,'actual_F2_native_rays':hits});print('ACTUAL F2 room physical precheck',n,before,[(x['target'],x['actual_first_visible_native_hit']) for x in hits],flush=True)
 v=old['actual_rows'][n]['camera'];loc=V(v['world_location']);q=Q(v['world_rotation_quaternion']);lens=v['lens']
 target=(.52,.57) if n<280 else (.43,.48);ht=.47 if n<280 else .29;width=.84 if n<280 else .67
 qq,ll,rr=fit(points(n),loc,q,lens,target,ht,width);anchors[n]=(q.inverted()@qq,ll/lens);print('ACTUAL F3 inside-room source projection',n,rr.tolist(),'lens',ll,flush=True)
def mix(n,ks):
 a=max(k for k in ks if k<=n);c=min(k for k in ks if k>=n);u=(n-a)/max(1,c-a);A,C=anchors[a],anchors[c];return A[0].slerp(C[0],u),A[1]*(1-u)+C[1]*u
for first,last,ks in [(232,279,[232,253,279]),(280,332,[280,310,332])]:
 for n in range(first,last+1):
  S.frame_set(n+1);update();v=old['actual_rows'][n]['camera'];q,m=mix(n,ks);cam.location=V(v['world_location']);cam.rotation_quaternion=Q(v['world_rotation_quaternion'])@q;cd.lens=v['lens']*m
  for a in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=a,frame=n+1)
  cd.keyframe_insert(data_path='lens',frame=n+1);update();pos=roomlocal(n);assert -(2.4 if n<280 else 2.45)-.025<=pos[1] and pos[2]<=3.07,(n,pos)
  if n in ks:
   hits=trace(n);rr=bbox(points(n),cam.location,cam.rotation_quaternion,cd.lens);post.append({'ordinal':n,'source_pts':n*256,'actual_F3_camera_local':pos,'actual_F3_native_rays':hits,'actual_F3_screen_bbox':rr.tolist(),'actual_F3_lens':cd.lens});print('ACTUAL F3 room enclosure',n,pos,rr.tolist(),[(x['target'],x['actual_first_visible_native_hit'],x['actual_native_target_role_clear']) for x in hits],flush=True)
  for o in caps:
   if not o.hide_render:
    ratio=32/cd.lens;o.location.y=1.56*ratio;o.scale=(ratio,)*3
    for a in ('location','scale'):o.keyframe_insert(data_path=a,frame=n+1)
  rows[n]['camera']['world_location']=list(cam.location);rows[n]['camera']['world_rotation_quaternion']=list(cam.rotation_quaternion);rows[n]['camera']['lens']=cd.lens
for o in [cam,cd,*caps]:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
S.frame_set(1);update();b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F3.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
src['actual_native_checkpoint_sha256']=h(out);src['actual_rows']=rows;src['actual_F3_camera_physical_enclosure']={'input_F2_sha256':h(F),'actual_F2_ray_occlusion_precheck':pre,'actual_F3_inside_room_ray_and_projection_postcheck':post,'physical_D_E2_F2_pose_light_sets_unchanged':True,'camera_location_exact_original_E2_for_101_interior_frames':True}
(O/'evidence/actual-native-action-contact-camera-track-F3.json').write_text(json.dumps(src,indent=2));(O/'evidence/actual-F3-actual-room-ray-and-projection.json').write_text(json.dumps(src['actual_F3_camera_physical_enclosure'],indent=2));print('ACTUAL NATIVE F3 saved before heavy render',h(out),flush=True)
exec(compile((O/'export_public_safe_native_F_numeric.py').read_text(),str(O/'export_public_safe_native_F_numeric.py'),'exec'))
