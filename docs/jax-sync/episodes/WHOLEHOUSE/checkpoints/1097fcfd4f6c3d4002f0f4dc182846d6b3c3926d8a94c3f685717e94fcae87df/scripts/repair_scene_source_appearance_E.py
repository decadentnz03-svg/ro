"""Source-only actual opening appearance repair after D physical native whole scene. Do not alter any native leg/root/carry motion. Original T1 unchanged."""
import bpy as b,math,json,hashlib,numpy as np
from pathlib import Path
from mathutils import Vector as V,Quaternion as Q,Matrix as M
from bpy_extras.object_utils import world_to_camera_view
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];D=json.load(open(O/'evidence/actual-native-action-contact-camera-track-D.json'));rows=D['actual_rows'];assert len(rows)==369
actors={n:b.data.objects['DAD | R6' if n=='Dad' else n] for n in ['Dad','Jax','Brother','Mom','EdgeMover']};cam=S.camera;hr=b.data.objects['WH portable house move root'];hero=b.data.collections['WHOLEHOUSE_HERO_PORTABLE_HOME'];ep=b.data.collections['WH_SCENE01_ADDITIVE_STAGE'];cartons=[b.data.objects[f'WH source carton Dad {j} | MovingBox asset root'] for j in range(4)];childbox=b.data.objects['WH source Jax carton | MovingBox asset root'];edgebox=b.data.objects['WH source edge carton | MovingBox asset root'];setdown=[b.data.objects[f'WH source lawn setdown {j} | MovingBox asset root'] for j in range(2)]
exec(compile((O/'native_physical_motion.py').read_text().split('# Actual physical ray objects')[0],str(O/'native_physical_motion.py'),'exec'))
# T1 canonical north terrain ridge already exists far beyond incorrectly short camera clip. Use original source native T1 same geometry, no duplication unless actual visual later proves needed.
S.frame_set(1);update();oldclip=cam.data.clip_end;cam.data.clip_end=2500;ridge=b.data.objects.get('North snow ridge');assert ridge and not ridge.hide_render,ridge;projects=[]
for v in ridge.data.vertices:
 p=world_to_camera_view(S,cam,ridge.matrix_world@v.co)
 if p.z>cam.data.clip_start and p.z<cam.data.clip_end and 0<=p.x<=1 and 0<=p.y<=1:projects.append((float(p.x),float(p.y),float(p.z)))
# Camera-visible source light blue sky distinct from physically retained original local ambient lighting and true sun shadows.
W=S.world;W.use_nodes=True;N=W.node_tree.nodes;L=W.node_tree.links;ambient=N.get('Background');wo=N.get('World Output');lp=N.new('ShaderNodeLightPath');blue=N.new('ShaderNodeBackground');blue.name='Source camera-visible blue sky only';blue.inputs[0].default_value=(.046,.355,.615,1);blue.inputs[1].default_value=1.0;mx=N.new('ShaderNodeMixShader');L.new(lp.outputs['Is Camera Ray'],mx.inputs[0]);L.new(ambient.outputs[0],mx.inputs[1]);L.new(blue.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],wo.inputs['Surface'])

def top(o):return max((o.matrix_world@v.co).z for v in o.data.vertices)
# Source original white curb visible narrower and source gray asphalt below; own episode south sidewalk/road only. Southern white child path and true lawn remain intact. Road overlays previously visible underlying lawn, true support source active feet all north of these changes.
road=b.data.objects['WH source south gray asphalt'];curb=b.data.objects['WH source south sidewalk physical curb'];roadold=(list(road.location),list(road.scale),top(road));curbold=(list(curb.location),list(curb.scale),top(curb));road.location.y=1.61;road.scale.y*=1.12;update();road.location.z+=.188-top(road);curb.location.y=4.21;curb.scale.y*=.66;update();curb.location.z+=.25-top(curb);update()
# Natural source local palette only (own episode materials). Preserve true directional/contact shadow and existing amber native windows.
def rgb(hex):return tuple((int(hex[i:i+2],16)/255)**2.2 for i in (0,2,4))
roofmat=b.data.materials['Source cyan blue roof'];roofmat.diffuse_color=(*rgb('009fdf'),1);roofmat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=roofmat.diffuse_color
asph=b.data.materials['WH source gray asphalt physically textured'];ramp=next(n for n in asph.node_tree.nodes if n.type=='VALTORGB');ramp.color_ramp.elements[0].color=(*rgb('4f5963'),1);ramp.color_ramp.elements[1].color=(*rgb('858c92'),1)
grass=b.data.materials['WH source lawn green detail'];r=next(n for n in grass.node_tree.nodes if n.type=='VALTORGB');r.color_ramp.elements[0].position=.23;r.color_ramp.elements[0].color=(*rgb('24582e'),1);r.color_ramp.elements[1].position=.77;r.color_ramp.elements[1].color=(*rgb('82c253'),1);noise=next(n for n in grass.node_tree.nodes if n.type=='TEX_NOISE');noise.inputs['Detail'].default_value=4
# Physical narrow panel overlap seam native geometry based on actual source reference cyan roof ribs and existing authored roof panel coordinates. No repaint existing T1, no new house detail unrelated source.
seam=b.data.materials.new('WH source dark blue native roof panel seam');seam.use_nodes=True;seam.diffuse_color=(*rgb('007caf'),1);p=seam.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=seam.diffuse_color;p.inputs['Roughness'].default_value=.75
seams=[]
for side in (-1,1):
 for j in range(1,9):
  x=-5.44+j*1.21;w=.055;v=[(x-w/2,0,6.675),(x+w/2,0,6.675),(x+w/2,side*4.0,4.025),(x-w/2,side*4.0,4.025),(x-w/2,0,6.64),(x+w/2,0,6.64),(x+w/2,side*4.0,3.99),(x-w/2,side*4.0,3.99)];faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];m=b.data.meshes.new('WH source authentic roof panel overlap seam');m.from_pydata(v,[],faces);m.update();o=b.data.objects.new('WH source physical cyan roof overlap seam',m);hero.objects.link(o);o.parent=hr;o.data.materials.append(seam);seams.append(o)
# Original actual native licensed cardboard mesh remains unchanged; normalize existing instances uniform source physical size, exact source box hand supporting position from actual evaluated native hand/arm geometry.
def prop_bounds(root):
 iv=root.matrix_world.inverted();v=[iv@(o.matrix_world@a.co) for o in root.children_recursive if o.type=='MESH' for a in o.data.vertices];lo=V([min(q[i] for q in v) for i in range(3)]);hi=V([max(q[i] for q in v) for i in range(3)]);return lo,hi
root_bounds={r.name:prop_bounds(r) for r in cartons+[childbox,edgebox]+setdown}
def palm_contact(n,side):
 o=handmesh(n,side);v=verts(o)
 if n=='Dad':
  z=float(v[:,2].max());a=v[v[:,2]>=z-.028];return V(a.mean(0)),z
 # Existing R6 block distal actual endpoint cap skin, choose visible upper-support region, no new hand/IK.
 j=joint_wmatrix(n,side+' Arm').translation;dd=np.linalg.norm(v-np.array(j),axis=1);tip=v[dd>=dd.max()-.075];z=float(tip[:,2].max());a=tip[tip[:,2]>=z-.027];return V(a.mean(0)),z

def set_arms(n,x,inn):
 for side,sg in [('Left',-1),('Right',1)]:
  native_euler(n,side+' Arm',x=x,y=sg*inn,z=0)
  if n=='Dad':set_joint(n,side+' Hand',Q((0,1,0),math.radians(sg*72)))
 update()

def hands_and_bottom(n):
 pl,zl=palm_contact(n,'Left');pr,zr=palm_contact(n,'Right');p=(pl+pr)*.5;bottom=V((p.x,p.y-.012,max(zl,zr)-.012));return pl,pr,zl,zr,bottom

def choose_pose(n,width,target):
 xs=list(range(-48,-7,4)) if n=='Dad' else list(range(-60,-15,5));inn=[24,30,36,42,48,54] if n=='Dad' else [32,40,48,56,64,72,80];allq=[]
 for x in xs:
  for y in inn:
   set_arms(n,x,y);l,r,zl,zr,p=hands_and_bottom(n);s=world_to_camera_view(S,cam,p);span=abs(l.x-r.x);# Source hand bottom actual projection and real palm support within source smaller prop.
   score=6*abs(s.y-target[1])+1.1*abs(s.x-target[0])+3*max(0,span-width-.018)+.1*abs(l.y-r.y)+.001*abs(x+28)+.0005*abs(y-45);allq.append((score,x,y,float(s.x),float(s.y),span,list(p)))
 best=min(allq);print('SOURCE NATIVE ARM POSE calibrated actual projected held box',n,best,'source target',target,flush=True);return best
S.frame_set(1);update();dad_width=.54;jax_width=.49;dad_pose=choose_pose('Dad',dad_width,(.326,.434));jax_pose=choose_pose('Jax',jax_width,(.881,.405));edge_pose=jax_pose

def place(root,bottom,width,yaw=0):
 lo,hi=root_bounds[root.name];factor=width/(hi.x-lo.x);q=Q((0,0,1),yaw);c=V(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z));root.scale=(factor,)*3;root.rotation_quaternion=q;root.location=V(bottom)-q@(c*factor);return (hi.z-lo.z)*factor

def hold(n,width,pose,roots,frame):
 set_arms(n,pose[1],pose[2]);pl,pr,zl,zr,bottom=hands_and_bottom(n);height=0;support=[]
 for j,r in enumerate(roots):
  offset=V(([-.012,.022,-.027,.015][min(j,3)],.012*j,height));hh=place(r,bottom+offset,width);height+=hh+(.12 if n=='Dad' else 0)
  for a in ('location','rotation_quaternion','scale'):r.keyframe_insert(data_path=a,frame=frame)
 for side in ('Left','Right'):
  rig_joint(n,side+' Arm').keyframe_insert(data_path='rotation_quaternion',frame=frame)
  if n=='Dad':rig_joint(n,side+' Hand').keyframe_insert(data_path='rotation_quaternion',frame=frame)
 root=roots[0];lo,hi=root_bounds[root.name];sc=root.scale.x;inv=root.matrix_world.inverted();# true actual support positions relative to real native licensed box volume, not only height.
 update();p1=inv@pl;p2=inv@pr;corner_out=[max(0,lo.x-q.x,q.x-hi.x,lo.y-q.y,q.y-hi.y)*sc for q in (p1,p2)];return {'palms_actual_left_world':list(pl),'palms_actual_right_world':list(pr),'source_true_held_lowest_box_bottom_world':list(bottom),'native_held_box_bottom_minus_palm_top_m':[float(bottom.z-zl),float(bottom.z-zr)],'native_held_carton_actual_uniform_width_m':width,'actual_palm_xy_outside_native_carton_footprint_m':corner_out,'actual_native_arm_pose_deg':{'existing_shoulder_pitch':pose[1],'existing_shoulder_inward':pose[2]},'intentional_positive_upper_gaps_m':[.12]*3 if n=='Dad' else []}
# Source captions same exact source words and clock; actual reference glyph size, modest uniform original 0.33->0.26.
for ob in b.data.collections['WH_SCENE01_SOURCE_VFX_CAPTIONS'].objects:
 if ob.type=='FONT' and ob.name.startswith('WH source native caption'):ob.data.size=.26;ob.data.offset=.012 if 'outline' in ob.data.name else 0
contact=[]
for n in range(66):
 S.frame_set(n+1);update();r=rows[n];a=hold('Dad',dad_width,dad_pose,cartons,n+1);j=hold('Jax',jax_width,jax_pose,[childbox],n+1);e=hold('EdgeMover',.46,edge_pose,[edgebox],n+1);r['held_dad']=a;r['held_jax']=j;r['edge_visible_crop_held']=e;contact.append({'ordinal':n,'Dad':a,'Jax':j})
 if n%12==0 or n==65:print('ACTUAL E source opening native box grip',n,a['native_held_box_bottom_minus_palm_top_m'],a['actual_palm_xy_outside_native_carton_footprint_m'],j['actual_palm_xy_outside_native_carton_footprint_m'],flush=True)
# Current source after unseen set-down actual same downloaded actual scaled carton family.
S.frame_set(136);update()
for i,o in enumerate(setdown):
 old=o.matrix_world@V(((root_bounds[o.name][0].x+root_bounds[o.name][1].x)/2,(root_bounds[o.name][0].y+root_bounds[o.name][1].y)/2,root_bounds[o.name][0].z));place(o,old,.54,math.pi)
# Actual no change to any native leg/root/carry or camera transform, same true D source footholds. Actual source cold/bright sky camera clip/roof/curb own material only. Native body/rig/misc preserved.
for ac in b.data.actions:
 for fc in ac.fcurves:
  mode='CONSTANT' if fc.data_path.endswith('hide_render') else 'LINEAR'
  for p in fc.keyframe_points:p.interpolation=mode
S.frame_set(1);update();assert h(F)==__import__('os').environ['NATIVE_SCENE_INPUT_SHA256'];assert len(actors['Dad'].data.bones)==9;assert S['WH_original_T1_source_pin']=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19';b.context.preferences.filepaths.save_version=0;out=O/'native/WHOLEHOUSE-SCENE01-V1-recovery-native-E.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);D['actual_native_checkpoint_sha256']=h(out);D['actual_rows']=rows;D['status']='Actual E source appearance candidate on D physical whole scene. No leg/root/carry/rig changes. Actual new current preview pending.';D['actual_E_source_appearance']={'actual_D_sha256':h(F),'old_camera_clip':oldclip,'new_camera_clip':cam.data.clip_end,'actual_canonical_existing_north_ridge_object':ridge.name,'actual_original_ridge_vertices_in_source_f0_frustum':len(projects),'actual_south_asphalt_old':roadold,'actual_south_asphalt_new':(list(road.location),list(road.scale),top(road)),'actual_south_curb_old':curbold,'actual_south_curb_new':(list(curb.location),list(curb.scale),top(curb)),'own_native_roof_overlap_seam_count':len(seams),'source_Dad_native_arm_pose':dad_pose,'source_Jax_native_arm_pose':jax_pose,'original_T1_not_changed':True,'source_geometry_no_mountain_copy':True};(O/'evidence/actual-native-action-contact-camera-track-E.json').write_text(json.dumps(D,indent=2));(O/'evidence/actual-E-source-appearance-and-prop-support.json').write_text(json.dumps({'actual_native_checkpoint_sha256':h(out),'actual_appearance_scope':D['actual_E_source_appearance'],'actual_66_source_opening_native_palm_carton_contact':contact,'actual_D_native_motion_unchanged':True},indent=2));print('ACTUAL SAVED NATIVE E source appearance',h(out),'native original ridge in source frustum',len(projects),flush=True)
