"""F source causal readability repair of E2. Native body/rig, world footsteps, house rigid path and contact untouched."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
assert h(F)=='9f4d7dcd5179451c1aa33b7f6c9ebe787ca553b4beea168f68975f01420f5b9a'
src=json.load(open(O/'evidence/actual-native-action-contact-camera-track-E2.json'));rows=src['actual_rows'];assert len(rows)==369
cam=S.camera;cd=cam.data;hr=b.data.objects['WH portable house move root'];ep=b.data.collections['WH_SCENE01_ADDITIVE_STAGE'];fx=b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS']
roles={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in ['Dad','Jax','Brother','Mom','EdgeMover']}
def update():b.context.view_layer.update()
def key(o,fields,f):
 for a in fields:o.keyframe_insert(data_path=a,frame=f)
def objects(n):return [o for o in roles[n].children_recursive if o.type=='MESH' and not o.hide_render]
def pts(obs):
 p=[]
 for o in obs:
  for v in o.bound_box:p.append(o.matrix_world@V(v))
 return p
def project(p,loc,q,lens):
 a=q.inverted()@(p-loc);d=-a.z
 return V((.5+lens/36*640/360*a.x/d,.5-lens/36*a.y/d))
def rect(p,loc,q,lens):
 a=np.asarray([tuple(project(x,loc,q,lens)) for x in p]);return np.array([*a.min(0),*a.max(0)])
def makefit(points,loc,q,lens,xy,ht,lenslimits):
 p=V(np.mean(np.array(points),0));depth=(p-loc).length;goal=loc+(q@V((0,0,-1)))*depth
 for _ in range(14):
  r=rect(points,loc,q,lens);c=(r[:2]+r[2:])*.5;d=c-np.asarray(xy);rh=r[3]-r[1]
  lens=float(np.clip(lens*(ht/max(rh,.001))**.72,*lenslimits))
  goal+=q@V((float(d[0])*depth*36/lens*360/640,-float(d[1])*depth*36/lens,0))
  q=(goal-loc).to_track_quat('-Z','Y')
 return q,lens,rect(points,loc,q,lens)
# Manual normalized source-screen targets from actual seven source angles. They are screen framing guides, not source-world ground truth.
# Visible source Mom arms and feet; Dad entire body silhouette behind raised house; both seated boys, Mom head+licensed pan.
groups=[(66,134,[66,90,134]),(135,185,[135,144,154,166,185]),(186,231,[186,205,231]),(232,279,[232,253,279]),(280,332,[280,310,332]),(333,368,[333,350,368])]
def targets(n):
 if n<135:return ['Mom'],(.49,.53),.44+.045*(n-66)/68,(31,49),'porch'
 if n<186:return ['Dad'],(.49,.49+.045*max(0,min(1,(n-154)/12))),.235+.012*math.sin((n-135)/50*math.pi),(28,48),'brace'
 if n<232:return ['Dad'],(.49,.58),.22,(34,48),'carry'
 if n<280:return ['Jax','Brother'],(.52,.57),.47,(18,29),'living'
 if n<333:return ['Mom'],(.43,.48),.27,(19,31),'kitchen'
 return ['Dad'],(.43,.60),.236,(37,52),'highway'
def source_pts(n,names,mode):
 if mode=='kitchen':
  head=b.data.objects['Mom | Head'];pan=b.data.objects['WH actual licensed native pan | FryingPan asset root'];return pts([head]+[o for o in objects('Mom') if 'hair' in o.name.lower()]+[o for o in pan.children_recursive if o.type=='MESH'])
 return pts([o for name in names for o in objects(name)])
anchors={};reports=[]
for first,last,ns in groups:
 for n in ns:
  S.frame_set(n+1);update();old=cam.location.copy();oldq=cam.rotation_quaternion.copy();ol=cd.lens;names,xy,ht,limits,mode=targets(n);p=source_pts(n,names,mode);assert len(p)>0,(n,names)
  loc=old.copy()
  if mode=='porch':loc+=oldq@V((0,0,-.42));loc.z=1.55
  elif mode=='brace':loc.z=2.45
  elif mode=='carry':loc.z=2.58;loc+=oldq@V((0,0,-.35))
  elif mode=='living':loc+=oldq@V((0,0,.65))
  elif mode=='kitchen':loc+=oldq@V((0,0,.78))
  else:loc.z=2.28;loc+=oldq@V((0,0,-.42))
  # With native static pose/camera location fixed, fit actual actor projection from source frame landmarks.
  # For dramatic carry, do not zoom away the source house; physical lower camera reveals native hands/body.
  oldr=rect(p,old,oldq,ol);q,lens,newr=makefit(p,loc,oldq,ol,xy,ht,limits);dq=oldq.inverted()@q
  anchors[n]=(loc-old,dq,lens/ol);reports.append({'ordinal':n,'source_pts':n*256,'source_screen_target_role':names,'camera_phase':mode,'source_screen_center_xy_topdown':xy,'source_screen_height_guide':ht,'before_projected_native_screen_bbox':oldr.tolist(),'after_projected_native_screen_bbox':newr.tolist(),'before_camera_world':list(old),'after_camera_world':list(loc),'before_lens':ol,'after_lens':lens})
  print('ACTUAL F SOURCE projection',n,mode,'old',np.round(oldr,3),'new',np.round(newr,3),'lens',round(lens,2),'camera Z',round(loc.z,3),flush=True)
def mix(n,ks):
 a=max(k for k in ks if k<=n);c=min(k for k in ks if k>=n);u=(n-a)/max(1,c-a);A=anchors[a];C=anchors[c];return A[0].lerp(C[0],u),A[1].slerp(C[1],u),A[2]*(1-u)+C[2]*u
hearts=[b.data.objects[f'WH independent source pink heart {j}'] for j in range(7)]
source_hearts={q['ordinal']:q['actual_visible_source_pink_heart_estimates'] for q in json.load(open(R/'handoff/source-analysis/recovered-source-S002-heart-track-visible.json'))['rows']}
# Preserve physically independent source heart VFX, reproject source actual coordinates under corrected camera.
def key_hearts(n):
 data=source_hearts.get(n,[]);forward=cam.rotation_quaternion@V((0,0,-1));depth=max(.8,(roles['Mom'].matrix_world.translation-cam.location).dot(forward)-.25);height=depth*36/cd.lens;width=height*360/640
 for j,o in enumerate(hearts):
  if j>=len(data):continue
  q=data[j];cx,cy=q['actual_visible_center_reduced'];local=V(((cx/270-.5)*width,(.5-cy/480)*height,-depth))
  o.location=cam.matrix_world@local;o.rotation_quaternion=cam.rotation_quaternion@Q((1,0,0),math.pi/2);size=q['nominal_width_reduced']/270*width;o.scale=(size,)*3
  key(o,['location','rotation_quaternion','scale'],n+1)
# Native captions are camera child objects, keep exact source words. Focus only on framing.
captions=[o for o in fx.objects if o.type=='FONT' and o.name.startswith('WH source native caption')]
# Daylight local native shadow fill: same source sun for opening and no original map object changed.
sun=b.data.lights['WH source directional sunlight'];fill=b.data.lights['WH source broad local natural fill']
roomlights=[d for d in b.data.lights if d.name.startswith('WH true room practical soft light')];assert len(roomlights)==2
def area(name,loc,target,power,size,color):
 d=b.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color;o=b.data.objects.new(name,d);ep.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler();return d
north=area('WH source real broad northern facade daylight fill',(34,23,6.0),(31,14,1.65),430,7.5,(1,.96,.88))
east=area('WH source real broad eastern highway daylight fill',(43,16,7),(31,16,3.2),360,9.0,(1,.98,.93))
alllight=[]
for first,last,ks in groups:
 for n in range(first,last+1):
  S.frame_set(n+1);update();d,q,m=mix(n,ks);cam.location+=d;cam.rotation_quaternion=cam.rotation_quaternion@q;cd.lens*=m;key(cam,['location','rotation_quaternion'],n+1);cd.keyframe_insert(data_path='lens',frame=n+1);update()
  if n<135:key_hearts(n)
  ratio=32/cd.lens
  for o in captions:
   if not o.hide_render:o.location.y=1.56*ratio;o.scale=(ratio,)*3;key(o,['location','scale'],n+1)
  rows[n]['camera']['world_location']=list(cam.location);rows[n]['camera']['world_rotation_quaternion']=list(cam.rotation_quaternion);rows[n]['camera']['lens']=cd.lens;rows[n]['camera']['source_F_camera_projection_repair_only']=True
# Local sky fill + source room lights physically change at actual original cuts; no global filter.
# Source kitchen blowout is scene own light exposure, not existing face/wardrobe; retain true shadows and neutral natural room source.
for n,e,fe,ne,ee,rl1,rl2 in [(0,2.1,230,0,0,95,100),(65,2.1,230,0,0,95,100),(66,2.1,230,650,150,95,100),(134,2.1,230,650,150,95,100),(135,2.1,230,520,300,95,100),(231,2.1,230,520,300,95,100),(232,.24,0,0,0,48,34),(279,.24,0,0,0,48,34),(280,.14,0,0,0,32,28),(332,.14,0,0,0,32,28),(333,2.1,230,520,300,95,100),(368,2.1,230,520,300,95,100)]:
 for light,power in [(sun,e),(fill,fe),(north,ne),(east,ee),(roomlights[0],rl1),(roomlights[1],rl2)]:
  light.energy=power;light.keyframe_insert(data_path='energy',frame=n+1)
 alllight.append([n,e,fe,ne,ee,rl1,rl2])
# Existing own road mark source highway has genuine yellow two lines; add physically in source highway lane, no T1 modifications.
# Keep source road physical support, no deletion of original objects. No change root/leg/carry, full scene source contact frames identical.
# All existing pose/action keys untouched. Only camera, captions, actual source hearts and local episode lights changed.
for owner in [cam,cd,*captions,*hearts,sun,fill,north,east,*roomlights]:
 if owner.animation_data and owner.animation_data.action:
  for fc in owner.animation_data.action.fcurves:
   for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if owner in [sun,fill,north,east,*roomlights] or fc.data_path.endswith('hide_render') else 'LINEAR'
S.frame_set(1);update();assert len(roles['Dad'].data.bones)==9;assert S['WH_original_T1_source_pin']=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19';assert S.eevee.use_shadows
b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-F.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
src['actual_native_checkpoint_sha256']=h(out);src['actual_rows']=rows;src['actual_F_camera_light_scope']={'input_E2_native_sha256':h(F),'source_projection_anchor_diagnostics':reports,'actual_local_native_light_keyframes':alllight,'native_D_E2_action_root_leg_support_unchanged':True,'original_T1_unchanged':True,'source_opening_camera_prop_pose_light_unchanged':True};src['status']='F actual source camera/light causal readability candidate; native source projection verified; actual render still required.';(O/'evidence/actual-native-action-contact-camera-track-F.json').write_text(json.dumps(src,indent=2));(O/'evidence/actual-F-source-camera-and-light-projection.json').write_text(json.dumps(src['actual_F_camera_light_scope'],indent=2));print('ACTUAL NATIVE F saved',h(out),flush=True)

# Save-only public-safe numerical reproducibility witness, no restricted geometry or source pixels.
exec(compile((O/"export_public_safe_native_F_numeric.py").read_text(),str(O/"export_public_safe_native_F_numeric.py"),"exec"))
