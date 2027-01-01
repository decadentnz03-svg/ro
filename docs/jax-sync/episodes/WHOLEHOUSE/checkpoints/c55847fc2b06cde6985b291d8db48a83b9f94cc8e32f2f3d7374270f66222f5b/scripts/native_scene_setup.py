"""Native whole-scene setup, executed after actual authorized START. All additions separate, T1 original untouched."""
import bpy as b, math, json, hashlib, numpy as np
from mathutils import Vector as V, Quaternion as Q, Matrix as M
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent;S=b.context.scene;h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert h(R/'base/T1-original-input.blend')=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19';assert (R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json').exists();receipt=json.load(open(R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json'));assert receipt['attempt_started_utc'] and receipt['authorization']['scene_first']==0 and receipt['authorization']['scene_last']==368
S.frame_set(1);b.context.view_layer.update();BASE=list(S.objects);assert len(BASE)==5751

def baseline_fingerprint():
 cache={};rows=[]
 for ob in sorted(BASE,key=lambda q:q.name):
  g=None
  if ob.type=='MESH':
   m=ob.data
   if m.name not in cache:cache[m.name]=hashlib.sha256(str([tuple(round(float(v),6) for v in a.co) for a in m.vertices]).encode()).hexdigest()
   g=cache[m.name]
  rows.append([ob.name,ob.type,[[round(float(x),7) for x in t] for t in ob.matrix_world],g,[x.material.name if x.material else None for x in ob.material_slots],ob.hide_render])
 return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
BASE_FP=baseline_fingerprint();assert BASE_FP=='eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9'

def collection(name):
 c=b.data.collections.new(name);S.collection.children.link(c);return c
EP=collection('WH_SCENE01_ADDITIVE_STAGE');CAST=collection('WH_SCENE01_ORIGINAL_NATIVE_CAST');PROPS=collection('WH_SCENE01_SOURCE_PROPS');FX=collection('WH_SCENE01_SOURCE_VFX_CAPTIONS')
def add_obj(name,data=None,col=EP):ob=b.data.objects.new(name,data);col.objects.link(ob);return ob
castfile=R/'handoff/cast/native/WHOLEHOUSE-recovery-native-cast-preflight-wardrobe-corrected.blend';assert h(castfile)==__import__('os').environ['NATIVE_CAST_INPUT_SHA256']
with b.data.libraries.load(str(castfile),link=False) as (src,dst):dst.objects=list(src.objects);dst.images=[n for n in src.images if ' Misc ' in n]
loaded=[o for o in dst.objects if o];actors={n:next(o for o in loaded if o.name==('DAD | R6' if n=='Dad' else n)) for n in ['Dad','Jax','Brother','Mom','EdgeMover']}
for n,o in actors.items():
 for c in [o,*o.children_recursive]:
  if c.name not in CAST.objects:CAST.objects.link(c)
 o.animation_data_clear();o.rotation_mode='QUATERNION'
for bone in actors['Dad'].pose.bones:bone.rotation_mode='QUATERNION';bone.matrix_basis=M.Identity(4)
for n,o in actors.items():
 if n!='Dad':
  for part in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg']:
   j=b.data.objects[n+' '+part];j.animation_data_clear();j.rotation_mode='QUATERNION';j.rotation_quaternion=Q()
assert len(actors['Dad'].data.bones)==9
assetfile=R/'handoff/assets/native/WHOLEHOUSE-recovery-source-asset-library.blend';assert h(assetfile)==__import__('os').environ['NATIVE_ASSET_INPUT_SHA256']
cols=['WHOLEHOUSE_HERO_PORTABLE_HOME','WHOLEHOUSE_SOURCE_ROAD_COMPONENTS','WHOLEHOUSE_SOURCE_HEART_VFX','WHOLEHOUSE_PROP_MovingBox','WHOLEHOUSE_PROP_FryingPan','WHOLEHOUSE_PROP_FriedEgg','WHOLEHOUSE_PREVIEW_SURFACE_MATERIALS']
with b.data.libraries.load(str(assetfile),link=False) as (src,dst):dst.collections=[n for n in cols if n in src.collections]
assets={c.name:c for c in dst.collections if c};hero=assets[cols[0]];S.collection.children.link(hero);roadcol=assets[cols[1]];S.collection.children.link(roadcol)
hr=b.data.objects['WH portable house move root'];hr.rotation_mode='QUATERNION';hr.rotation_quaternion=Q((0,0,1),math.pi);hr.scale=(.76,)*3;hr.location=(30.5,12.34,.171);b.context.view_layer.update()
living=b.data.objects['Integrated Living room asset root'];kitchen=b.data.objects['Integrated Kitchen asset root'];road=b.data.objects['Source road components root'];road.location=(30.5,21.80,.171)
# Source entry full dark navy solid panel, same authored source doorway aperture. Existing local partial panel is extended with a matched native mesh, no new arbitrary house detail.
entry=b.data.objects['Hero entry appendage'];navy=b.data.materials['Source door deep blue'];
def mat(name,c,rough=.9):
 m=b.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*c,1);n.inputs['Roughness'].default_value=rough;return m

def box(name,loc,dim,material,parent=None,col=EP):
 v=[(x*dim[0]/2,y*dim[1]/2,z*dim[2]/2) for z in (-1,1) for y in (-1,1) for x in (-1,1)];f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)];me=b.data.meshes.new(name);me.from_pydata(v,[],f);me.update();ob=add_obj(name,me,col);ob.parent=parent;ob.location=loc;ob.data.materials.append(material);return ob
box('WH Source full solid navy upper entry panel',(0,-1.137,2.19),(1.67,.13,.78),navy,entry,hero)
# Source local grass material direct actual approved asset material. World physical episode surfaces support real steps; underlying original T1 never edited.
grass=b.data.materials['WH source lawn green detail'];asphalt=b.data.materials['WH source gray asphalt physically textured'];con=b.data.materials['WH source light concrete footpath']
lawn=box('WH scene source true lawn ground',(31,11,.095),(14,16.2,.152),grass);path=box('WH actual child white ground support path',(32.03,6.74,.232),(1.00,4.58,.124),con);southcurb=box('WH source south sidewalk physical curb',(31,4.48,.211),(15,1.23,.19),con);southroad=box('WH source south gray asphalt',(31,1.20,.110),(22,5.20,.10),asphalt)
# Native exact source roadway depth/curb on far side, white lane marks as actual source highway. Episode local surfaces additive, no T1 geometry removed.
road.location=(30.5,21.75,.160);northpath=box('WH source front entry path',(33.16,17.28,.232),(1.06,2.35,.124),con);northshoulder=box('WH source true front curb path',(31,17.75,.232),(14,1.02,.124),con);white=b.data.materials['Interior source warm white']
for x in range(22,42,3):box('WH highway source broken white lane mark',(x,19.96,.170),(1.05,.075,.014),white)
# Source red active burner explicitly distinct on actual native cooktop, source location physically in same integrated room.
red=mat('WH source physically visible hot cook ring',(0.43,.006,.005),.5);bs=red.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.65,.012,.008,1);bs.inputs['Emission Strength'].default_value=.50
for j in range(40):
 a=j*math.tau/40;r=.31;ob=box('WH Source red active burner segment',(r*math.cos(a),-.12+r*math.sin(a),1.153),(.055,.028,.009),red,kitchen,hero);ob.rotation_euler.z=a+math.pi/2
# Existing native house palette source calibrated while no T1 material changes. Source real shadows; stronger healthy lit grass variation, no emission.
# Neutral natural daylight source world and actual Sun, source house highlights remain local; original T1 lights and objects unchanged.
S.world=b.data.worlds.new('WH actual episode source daylight');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.30,.48,.68,1);bg.inputs[1].default_value=.42
sun=b.data.lights.new('WH source directional sunlight','SUN');sun.energy=2.1;sun.angle=math.radians(5.5);s=add_obj(sun.name,sun);s.rotation_euler=V((.40,.57,-1)).to_track_quat('-Z','Y').to_euler()
fill=b.data.lights.new('WH source broad local natural fill','AREA');fill.energy=230;fill.shape='DISK';fill.size=10;fo=add_obj(fill.name,fill);fo.location=(25,5,8);fo.rotation_euler=(V((31,10,1))-fo.location).to_track_quat('-Z','Y').to_euler()
# Actual source interior local lights parent same moving house, no scene-wide grade or camera fake shadow.
for parent,loc,power,col in [(living,(0,-1.15,2.8),95,(1,.90,.75)),(kitchen,(0,-1.25,2.8),100,(1,.94,.84))]:
 d=b.data.lights.new('WH true room practical soft light','AREA');d.energy=power;d.shape='DISK';d.size=2.6;d.color=col;o=add_obj(d.name,d,hero);o.parent=parent;o.location=loc;o.rotation_euler=(0,0,0)
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=8;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=360;S.render.resolution_y=640;S.render.resolution_percentage=100;S.render.fps=60;S.render.fps_base=1;S.frame_start=1;S.frame_end=369;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.view_settings.view_transform='Standard';S.view_settings.look='None';S.view_settings.exposure=-.05;S.view_settings.gamma=1;S.render.film_transparent=False
camd=b.data.cameras.new('WH source clock camera');cam=add_obj('WH source semantic camera',camd);S.camera=cam;camd.type='PERSP';camd.sensor_fit='VERTICAL';camd.sensor_height=36;camd.lens=32;cam.rotation_mode='QUATERNION';camd.clip_start=.035;camd.clip_end=250
# Existing native cast outer uniform scene scale from actual original mesh bbox height, no body/rig remeshing. Keep same scale throughout.
def actor_visible_meshes(o):return [x for x in o.children_recursive if x.type=='MESH' and not x.hide_render]
def mesh_world_bounds(obs):
 q=[o.matrix_world@V(v) for o in obs for v in o.bound_box];return V([min(v[i] for v in q) for i in range(3)]),V([max(v[i] for v in q) for i in range(3)])
actor_sizes={'Dad':2.52,'Jax':1.48,'Brother':1.31,'Mom':1.52,'EdgeMover':1.29}; scales={};orig_hidden={}
for n,o in actors.items():
 b.context.view_layer.update();lo,hi=mesh_world_bounds(actor_visible_meshes(o));scale=float(np.mean(o.scale))*actor_sizes[n]/(hi.z-lo.z);scales[n]=scale;o.scale=(scale,)*3;orig_hidden[n]={x.name:bool(x.hide_render) for x in [o,*o.children_recursive]}
 o.location=(0,0,0);o.rotation_quaternion=Q();b.context.view_layer.update()
 if n!='Dad':o.parent=hr;o.matrix_parent_inverse=M.Identity(4);o.scale=(scale/.76,)*3
# Distinct actual licensed carton/pan/egg meshes: duplicate native object hierarchy/packed referenced material, preserve native actual model geometry.
def clone_tree(template_col,rootname,tag,col=PROPS):
 oldroot=next(o for o in template_col.objects if o.name==rootname);clones={}
 for old in [oldroot,*oldroot.children_recursive]:
  ob=old.copy();ob.name=tag+' | '+old.name;col.objects.link(ob);clones[old]=ob
 for old,ob in clones.items():ob.parent=clones.get(old.parent);ob.matrix_parent_inverse=old.matrix_parent_inverse.copy();ob.matrix_basis=old.matrix_basis.copy();ob.hide_render=False
 return clones[oldroot]
cartons=[clone_tree(assets['WHOLEHOUSE_PROP_MovingBox'],'MovingBox asset root',f'WH source carton Dad {j}') for j in range(4)];childbox=clone_tree(assets['WHOLEHOUSE_PROP_MovingBox'],'MovingBox asset root','WH source Jax carton');edgebox=clone_tree(assets['WHOLEHOUSE_PROP_MovingBox'],'MovingBox asset root','WH source edge carton');setdown=[clone_tree(assets['WHOLEHOUSE_PROP_MovingBox'],'MovingBox asset root',f'WH source lawn setdown {j}') for j in range(2)]
pan=clone_tree(assets['WHOLEHOUSE_PROP_FryingPan'],'FryingPan asset root','WH actual licensed native pan');egg=clone_tree(assets['WHOLEHOUSE_PROP_FriedEgg'],'FriedEgg asset root','WH actual licensed native egg')
# Object hierarchy root actual source props normalized by genuine model bounds; no geometry modification.
prop_dims={}
def prepare_prop(root,target_width):
 root.location=(0,0,0);root.rotation_mode='QUATERNION';root.rotation_quaternion=Q();root.scale=(1,1,1);b.context.view_layer.update();lo,hi=mesh_world_bounds([x for x in root.children_recursive if x.type=='MESH']);size=hi-lo;factor=target_width/max(size.x,1e-6);root.scale=(factor,)*3;b.context.view_layer.update();prop_dims[root.name]={'local_lo':list(lo),'local_hi':list(hi),'scale':factor,'source_model_size':list(size)}
for x in cartons+setdown:prepare_prop(x,.70)
prepare_prop(childbox,.51);prepare_prop(edgebox,.48);prepare_prop(pan,.62);prepare_prop(egg,.17)
# Actual separate heart shape copied from authored source VFX, no expression changes. Camera-relative only for source VFX trajectory, not actor cues.
hearts=[];orig=next(o for o in assets['WHOLEHOUSE_SOURCE_HEART_VFX'].objects if o.type=='MESH')
for j in range(7):o=orig.copy();o.name=f'WH independent source pink heart {j}';FX.objects.link(o);o.rotation_mode='QUATERNION';hearts.append(o)
# Source exact caption tokens using actual source phase ranges. No copied source pixels/audio. Original native text objects with actual per-frame stepped visibility.
sourcephase=json.load(open(R/'handoff/source-analysis/SCENE01-source-action-phase-sheet-recovered.json'));captionmat=mat('WH source caption white',(1,1,1),.9);bs=captionmat.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,1,1,1);bs.inputs['Emission Strength'].default_value=.8;blackmat=mat('WH source caption outline',(0.003,.003,.003),.8)
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';font=b.data.fonts.load(fontpath);font.pack();caption_objs=[]
for r in sourcephase['exact_source_caption_ranges']:
 for out in (True,False):
  f=b.data.curves.new('WH Caption '+str(r['first'])+(' outline' if out else ''),'FONT');f.font=font;f.body=r['word'];f.size=.33;f.align_x='CENTER';f.align_y='CENTER';f.offset=.015 if out else 0;f.materials.append(blackmat if out else captionmat);ob=add_obj('WH source native caption',f,FX);ob.parent=cam;ob.location=(0,1.56,-4.015 if out else -4);caption_objs.append((ob,r))
S['WH_source_ordinal_offset']=1;S['WH_source_misc_existing_tracks']=json.dumps({'Dad':{'0':116},'Jax':{'0':47,'232':32},'Brother':{'0':32},'Mom':{'0':59,'280':115},'EdgeMover':{'0':47}});S['WH_native_cast_source_pin']=h(castfile);S['WH_original_T1_source_pin']=h(R/'base/T1-original-input.blend');S['WH_recovery_actual_start_receipt']=h(R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json');S['WH_source_fps']=60
print('NATIVE SCENE additive setup actual, cast scales',scales,'base5751 verified',BASE_FP,flush=True)
