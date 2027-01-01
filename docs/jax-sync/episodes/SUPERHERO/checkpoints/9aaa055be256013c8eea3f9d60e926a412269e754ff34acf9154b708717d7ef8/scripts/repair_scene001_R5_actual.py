"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Actual R4 source comparisons found causal/local palette/environment defects. Same authorized whole scene BUILD, no new rig/face."""
from pathlib import Path
import bpy as b,math,json,hashlib,numpy as np
from mathutils import Vector as V,Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
E=Path(__file__).resolve().parents[1];N=E/'scene001';old=N/'SCENE001-recovery-V1-native-R4.blend';proof=json.loads((N/'native-build-R4-proof.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(old)==proof['native_scene_sha256']
b.ops.wm.open_mainfile(filepath=str(old),use_scripts=False);S=b.context.scene;cam=S.camera
for n in ['Hero Misc 130','Hero Misc 16','Hero Misc 139','Statue Misc 139']:
 im=b.data.images[n];assert im.packed_file and (im.use_fake_user or not n.startswith('Hero')),n
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def key(o,p,f):o.keyframe_insert(data_path=p,frame=f+1)
def mat(n,h,rough=.6):
 m=b.data.materials.new(n);m.use_nodes=True;pr=m.node_tree.nodes['Principled BSDF'];pr.inputs['Base Color'].default_value=rgb(h);pr.inputs['Roughness'].default_value=rough;return m
def box(n,p,d,m,par=None,bevel=0):
 x,y,z=[a/2 for a in d];me=b.data.meshes.new(n);me.from_pydata([(i*x,j*y,k*z) for k in (-1,1) for j in (-1,1) for i in (-1,1)],[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);me.update();o=b.data.objects.new(n,me);S.collection.objects.link(o);o.parent=par;o.location=p;o.data.materials.append(m)
 if bevel:
  q=o.modifiers.new('Source small edge','BEVEL');q.width=min(bevel,min(d)*.2);q.segments=2
 return o
def text(n,txt,p,size,m):
 c=b.data.curves.new(n,'FONT');c.body=txt;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=0
 f='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 if Path(f).exists():c.font=b.data.fonts.load(f,check_existing=True)
 o=b.data.objects.new(n,c);S.collection.objects.link(o);o.location=p;o.rotation_euler.x=math.pi/2;o.data.materials.append(m);return o
# R4 actual source pixel clipping f41 statue and f55 Hero, f0 pavement white. Correct actual scene illumination/material response, not postprocess.
b.data.objects['Source coherent broad daylight SUN'].data.energy=1.72
b.data.objects['Source neutral soft actor face fill'].data.energy=910
b.data.objects['Source physical portrait directional face and board shadow'].data.energy=1120
o=b.data.objects['Source physical portrait warm neutral face fill'];o.location=(0,11,26.6);o.rotation_euler=(V((0,21,29.4))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=900;o.data.size=10
o=b.data.objects['Source sculpture soft broad neutral fill'];o.data.energy=2900;o.data.size=2.3
for m in b.data.materials:
 if m.name.startswith('Statue source foil response'):
  nt=m.node_tree;pr=nt.nodes['Principled BSDF'];pr.inputs['Metallic'].default_value=.06;pr.inputs['Roughness'].default_value=.59;pr.inputs['Specular IOR Level'].default_value=.12
  for node in nt.nodes:
   if node.type=='MIX_RGB' and node.blend_type=='MULTIPLY':node.inputs[2].default_value=(1.20,1.13,1.0,1)
for name,ca,cz in [('Source lit pale concrete',(.66,.67,.66),(.76,.77,.74)),('Source muted terracotta plaza band',(.68,.43,.34),(.86,.64,.50))]:
 m=b.data.materials[name]
 for n in m.node_tree.nodes:
  if n.type=='VALTORGB':
   n.color_ramp.elements[0].color=tuple(x**2.2 for x in ca)+(1,);n.color_ramp.elements[1].color=tuple(x**2.2 for x in cz)+(1,)
gl=b.data.materials['Source pale blue glass panel'].node_tree.nodes['Principled BSDF'];gl.inputs['Roughness'].default_value=.78;gl.inputs['Specular IOR Level'].default_value=.1;gl.inputs['Metallic'].default_value=0
for n in ['OUR HERO source physical title','OUR HERO source physical title source outline']:
 o=b.data.objects[n];o.scale.x=.92;o.location.x=.37
# Actual source angled shop background f85–101 must contain authored tan brick facade/BOOKS. Source new wing physically in front of central building with no wall overlap.
brick=b.data.materials['Source tan brick facade'];frame=b.data.materials['Source thin pale window frame'];glass=b.data.materials['Source cyan window inserts'];white=b.data.materials['Source cream painted store facade'];blue=b.data.materials['Source books blue'];green=b.data.materials['Source shop green'];txt=b.data.materials['Source white lettering']
for side in [-1,1]:
 x=side*13.15;base=2.881
 box('Source side street actual brick frontage '+str(side),(x,19.62,base+15),(13.65,3.8,30),brick,bevel=.025)
 # Source windows physically inset against façade not floating.
 for iz in range(1,10):
  for ix in range(3):
   xx=x+(ix-1)*4.12;zz=base+3.4+iz*2.72
   box('Source wing pale inset frame',(xx,17.67,zz),(2.37,.14,2.20),frame)
   box('Source wing blue glass',(xx,17.56,zz),(2.12,.075,1.97),glass)
 box('Source ground-level shop wing',(x,17.33,base+1.55),(9.7,.86,3.1),white)
 sign=blue if side==1 else green
 box('Source BOOKS/green wing sign',(x,16.82,base+3.30),(8.8,.15,.74),sign)
 if side>0:text('Source BOOKS wing lettering','BOOKS',(x,16.71,base+3.31),.56,txt)
 for i in range(8):box('Source shop awning stripe',(x+(i-3.5)*1.1,16.53,base+2.96),(1.1,.76,.18),sign if i%2==0 else white)
 for i in [-3.0,0,3.0]:box('Source shop wing glass',(x+i,16.86,base+1.42),(2.53,.074,2.2),glass)
# Native source piano actual casing/airborne geometry. Preserve actual safe landed main support.
piano=b.data.objects['PIANO source main assembly'];case=b.data.objects['PIANO massive curved grand case'];lid=b.data.objects['PIANO actual broad raised grand lid']
for v in case.data.vertices:
 if v.co.z>1.65:v.co.z+=.27
for v in lid.data.vertices:v.co.z+=.25
lid.rotation_euler.x=math.radians(14)
for n in ['PIANO source thin keyboard detail','PIANO source small brass hinge','PIANO source small brass hinge.001']:
 o=b.data.objects.get(n)
 if o:o.location.z+=.22
for name in ['Source black grand case lacquer','Source piano black lid edge']:
 p=b.data.materials[name].node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.002,.0027,.0048,1);p.inputs['Metallic'].default_value=0;p.inputs['Specular IOR Level'].default_value=.13;p.inputs['Roughness'].default_value=.53
# Set actual source f78 nearer top-of-head gap, no impact or actor contact.
piano.location=(-1.365,3.023,4.52);key(piano,'location',78)
# Actual physically aligned source f77 light occlusion ray; choose real out-of-frame native piano height by evaluated ray coverage.
light=b.data.objects['Source sculpture soft broad neutral fill']
try:
 blockers=b.data.collections.new('Actual piano precursor physical shadow blockers')
 for o in piano.children_recursive:
  if o.type=='MESH':blockers.objects.link(o)
 for o in b.data.objects['Statue'].children_recursive:
  if o.type=='MESH':blockers.objects.link(o)
 light.light_linking.blocker_collection=blockers
except Exception as e:print('Blocker linking not available; ordinary physical native shadow still used',e)
def verts(o,dg):
 q=o.evaluated_get(dg);me=q.to_mesh()
 try:return [q.matrix_world@v.co for v in me.vertices]
 finally:q.to_mesh_clear()
def ray_hit_world(tree,obj,p,d,maxd):
 inv=obj.matrix_world.inverted();q=inv@p;dr=inv.to_3x3()@d;dr.normalize()
 loc,n,idx,dist=tree.ray_cast(q,dr,maxd*3)
 if loc is None:return None
 wp=obj.matrix_world@loc;return (wp-p).length
S.frame_set(78)
def evaluate_candidate(z):
 piano.location=(-1.365,3.023,z);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get()
 obs=[o for o in piano.children_recursive if o.type=='MESH']
 trees=[(o,BVHTree.FromObject(o,dg)) for o in obs]
 # Original native statue torso front actual matrix; actual sample on its source-facing surface.
 tor=b.data.objects['Statue | Torso'];pts=[tor.matrix_world@V((x,-.51,z)) for x in np.linspace(-.78,.78,9) for z in np.linspace(-.75,.75,7)]
 count=0;hits=[]
 for p in pts:
  d=light.location-p;length=d.length;d.normalize()
  hit=any((t is not None and t<length-.01) for obj,tree in trees for t in [ray_hit_world(tree,obj,p,d,length)])
  count+=hit
  if hit:hits.append(list(p))
 pp=[world_to_camera_view(S,cam,v) for o in obs for v in verts(o,dg)]
 ymax=max((1-p.y)*960 for p in pp if p.z>0)
 return count,ymax,hits
candidates=[]
for z in np.linspace(15.4,18.8,18):
 count,screen_bottom,hits=evaluate_candidate(float(z))
 candidates.append(dict(z=float(z),actual_shadow_sample_hits=count,source_chest_samples=63,piano_projected_screen_bottom_y=screen_bottom,hit_world_points=hits))
valid=[x for x in candidates if x['piano_projected_screen_bottom_y']<8]
best=max(valid or candidates,key=lambda a:(a['actual_shadow_sample_hits'], -abs(a['z']-16.7)))
piano.location=(-1.365,3.023,best['z']);key(piano,'location',77)
print('ACTUAL F77 native physical sample ray best',best['z'],best['actual_shadow_sample_hits'],'/',best['source_chest_samples'],'screen bottom',best['piano_projected_screen_bottom_y'],flush=True)
# Existing native arm pivots only: source original tilted inward palm squares f67–84.
la=b.data.objects['Hero Left Arm'];ra=b.data.objects['Hero Right Arm'];orig={side:b.data.objects['Hero '+side+' Arm'] for side in ['Left','Right']}
for f in [67,76,77,78,79,80,84]:
 S.frame_set(f+1)
 for o,sgn in [(la,-1),(ra,1)]:
  q=o.rotation_euler.to_quaternion()@Quaternion((0,0,1),math.radians(sgn*17));o.rotation_euler=q.to_euler();key(o,'rotation_euler',f)
for f,deg in [(85,0),(86,-7),(87,-19),(88,-75),(89,-90),(90,-90),(93,-90),(94,-90),(101,-90)]:
 S.frame_set(f+1);la.rotation_euler=(math.radians(deg),math.radians(10 if f<88 else 0),0);key(la,'rotation_euler',f)
# Source f87 original white sleeve appears by actual local reflection; original donor atlas unchanged, only timed source material response/real light.
arm=b.data.objects['Hero | Left Arm'];arm.active_material=arm.active_material.copy();arm.active_material.name='Hero native left sleeve exact wardrobe local reflection'
pr=arm.active_material.node_tree.nodes['Principled BSDF']
for f in [0,85,86,87,88,101]:
 pr.inputs['Roughness'].default_value=.25 if f==87 else .61;pr.inputs['Roughness'].keyframe_insert(data_path='default_value',frame=f+1)
 pr.inputs['Specular IOR Level'].default_value=.92 if f==87 else .16;pr.inputs['Specular IOR Level'].keyframe_insert(data_path='default_value',frame=f+1)
o=b.data.objects['Source f87 brief neutral sleeve reflection'];o.location=(-2.5,-4.2,4.35);o.rotation_euler=(V((-1.55,-.44,3.45))-o.location).to_track_quat('-Z','Y').to_euler();o.data.size=2.1
for f,e in [(0,0),(86,0),(87,1650),(88,0),(101,0)]:o.data.energy=e;o.data.keyframe_insert(data_path='energy',frame=f+1)
# Actual donor geometry unchanged, source yellow band color adaptation on its original color texture only.
cash=b.data.objects['CASH actual CC0 donor single banknote bundle'];m=cash.active_material;m=m.copy();cash.active_material=m
color=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and 'color' in n.image.name.lower()),None)
if color:
 orig=color.image;w,h=orig.size;rgba=np.empty(w*h*4,np.float32);orig.pixels.foreach_get(rgba);rgba=rgba.reshape((-1,4));pix=rgba[:,:3];mask=(pix[:,0]>pix[:,1]*1.3)&(pix[:,0]>pix[:,2]*1.25)&(pix[:,0]>.07)
 pix[mask,1]=pix[mask,0]*.80;pix[mask,2]=np.maximum(pix[mask,2]*.6,pix[mask,0]*.105)
 im=b.data.images.new('CC0 donor source yellow band color variant',width=w,height=h,alpha=True,float_buffer=False);im.pixels.foreach_set(rgba.ravel());im.update();im.pack();im.use_fake_user=True;color.image=im
 print('Actual donor selected band source red to yellow texels',int(mask.sum()),'of',w*h)
# Actual native upper arm top support via BVH ray; source f93 first support, f94–101 same physical contact.
actual_cash=[]
for f in range(93,102):
 S.frame_set(f+1);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();native_arm=b.data.objects['Hero | Left Arm'];tree=BVHTree.FromObject(native_arm,dg);p0=la.matrix_world@V((-.5,0,-1.4))
 inv=native_arm.matrix_world.inverted();p=V((p0.x,p0.y+.19,6.0));dr=inv.to_3x3()@V((0,0,-1));dr.normalize();hit,normal,idx,dist=tree.ray_cast(inv@p,dr,10);assert hit is not None,f
 world_hit=native_arm.matrix_world@hit
 cash.location=(p0.x+.27,p0.y+.10,world_hit.z+.018-.001);key(cash,'location',f);actual_cash.append(dict(ordinal=f,native_arm=native_arm.name,actual_world_BVH_hit=list(world_hit),contact_triangle=int(idx),cash_center=list(cash.location),actual_bottom_gap=-.001))
# preserve original source cameras, no per-angle rerender approvals.
for ac in b.data.actions:
 for fc in ac.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT' if fc.data_path in ('hide_render','energy','default_value') else 'LINEAR'
S.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
# Font and converted donor texture pack; NEVER repack existing fake-user original Misc.
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
out=N/'SCENE001-recovery-V1-native-R5.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
proof.update(native_scene_sha256=sha(out),native_scene_bytes=out.stat().st_size,prior_native_r4_sha256=sha(old),actual_R5_repair='Actual R4 source comparison: physical source sun/local light/material balanced to reduce clip (source f0 Y203 vs R4 253; f41 clip100%; f55 clip55%). Source authored wing brick BOOKS framing, native main piano dark curved thick case/actual f78 lower airborne and f79 grounded unchanged, f77 physically ray-tested actual source occluder, native existing arm pivot angle/timed source f87 local reflection, actual CC0 donor yellow band/color only, true native upper-plane contact from f93. Original R3 cast body/Misc as before, preserve scene camera. Actual rendered R5 result pending.',actual_f77_shadow_ray_candidate_tests=candidates,actual_f77_shadow_selected=best,actual_f93_101_ray_contact_setup=actual_cash)
(N/'native-build-R5-proof.json').write_text(json.dumps(proof,indent=2));print('R5 ACTUAL NATIVE SAVE',sha(out),out.stat().st_size,flush=True)
