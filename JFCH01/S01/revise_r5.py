"""R5 actual witness-led revision; native only, no render. Locked actor-only Dad contextual role."""
import bpy,math,hashlib,json,sys
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,pi
base=Path(sys.argv[sys.argv.index('--')+1]); donor=Path(sys.argv[sys.argv.index('--')+2])
source=Path(bpy.data.filepath); assert hashlib.sha256(source.read_bytes()).hexdigest()=='041248cb71d062de9baa9d39cc8e5bb0f9a9f4ac93154f207a1b39a1c68e8b82'
assert hashlib.sha256(donor.read_bytes()).hexdigest()=='e4fee0f57820ed91bebabb7d54ccd882f6b161902f6905d7c9da8e161615128f'
s=bpy.context.scene;O=bpy.data.objects;h=bpy.data.collections['02 • Haus / Wintergarten'];snow=bpy.data.collections['03 • Nachbarhaus / Gartenweg'];cast=bpy.data.collections['01 • individuelle native R6-Figuren']
# Original whole-ten actor-only donor, exact contextual father; no prior picture/camera/motion.
inv=json.loads((donor.parent/'inventory.json').read_text())
names=[x['object'] for x in inv['actors']['DAD | R6']['parts']]
assert len(names)==232 and not(set(names)&set(O.keys()))
with bpy.data.libraries.load(str(donor),link=False) as (a,b):b.objects=names
for o in b.objects:
 cast.objects.link(o);o.animation_data_clear()
D=O['DAD | R6'];assert D.type=='ARMATURE' and len(D.data.bones)==9
if D.data.animation_data:D.data.animation_data_clear()
for b in D.pose.bones:b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion();b.scale=(1,1,1);b.location=(0,0,0)
D.scale=(.82,)*3;D.rotation_mode='XYZ';D.rotation_euler=(0,0,-.50)
D.location=(5.0,2.43,0.)
bpy.context.view_layer.update()
d=bpy.context.evaluated_depsgraph_get()
legs=[o for o in D.children_recursive if o.type=='MESH' and 'leg | sculpt' in o.name.lower()]
assert len(legs)==2
def bounds(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 return [e.matrix_world@Vector(v) for v in e.bound_box]
minz=min(min(v.z for v in bounds(o)) for o in legs)
D.location.z-=minz; active=tuple(D.location)
bpy.context.view_layer.update()
dad_visible={o.name:not o.hide_render for o in [D,*D.children_recursive]}
dadbox=[v for o in D.children_recursive if o.type=='MESH' and not o.hide_render for v in bounds(o)]
dad_dims=[[min(v[k] for v in dadbox),max(v[k] for v in dadbox)] for k in range(3)]
for f in [1,234,235,271]:
 D.location=active if f>=235 else (25.,8.,active[2]);D.keyframe_insert('location',frame=f)
 D.keyframe_insert('rotation_euler',frame=f)
 for o in [D,*D.children_recursive]:
  o.hide_render=not(f>=235 and dad_visible[o.name]);o.keyframe_insert('hide_render',frame=f)
# No active source transfer role, separate background stance: root and actual rest bones maintained; gentle head attention if actual rig.
for ac in [D.animation_data.action,*[o.animation_data.action for o in D.children_recursive if o.animation_data and o.animation_data.action]]:
 for fc in ac.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
def mat(n,color,rough=.6):
 m=bpy.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;return m
new=[]
def link(o,c):
 for q in list(o.users_collection):q.objects.unlink(o)
 c.objects.link(o);new.append(o.name);return o
def box(n,loc,dims,m,c,bev=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  z=o.modifiers.new('subtle solid edge','BEVEL');z.width=bev;z.segments=2
  z=o.modifiers.new('weighted surface normals','WEIGHTED_NORMAL')
 return link(o,c)
def cyl(n,loc,r,hgt,m,c):
 bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=hgt,location=loc);o=bpy.context.object;o.name=n;o.data.materials.append(m);return link(o,c)
def exist(n):return bpy.data.materials[n]
cream=exist('ivory wall'); trim=exist('warm painted moulding'); oak=exist('heartwood'); siding=exist('house in sage'); snowmat=exist('dry snow'); fir=exist('fir green')
ceilm=mat('room ceiling / warm porcelain',(.77,.70,.56)); crown=mat('crown / mellow cream',(.86,.81,.66)); bark=mat('tree trunk / dark walnut',(.14,.058,.022)); bases=mat('Christmas tree base / burgundy felt',(.30,.025,.033));roof=mat('winter roof / charcoal shingles',(.032,.058,.079));stepm=mat('porch wood / dark oak',(.21,.087,.032));side=mat('return siding / desaturated teal',(.15,.32,.32))
# Real architecture encloses in-frame wall/ceiling gap. Side walls and roof extended behind framing without blocking actors.
box('R5 actual room ceiling',(0,-.84,7.40),(17.22,13.38,.20),ceilm,h)
box('R5 left return wall',(-8.55,-.84,3.65),(.28,13.38,7.3),cream,h)
box('R5 right return wall',(8.55,-.84,3.65),(.28,13.38,7.3),cream,h)
box('R5 rear crown molding',(0,5.44,7.10),(17,.26,.33),crown,h,.018)
for x in (-8.34,8.34):box('R5 side crown molding',(x,-.84,7.1),(.26,13.0,.33),crown,h,.015)
# True tree trunk intersects foliage as assembled tree and base grounded on real oak floor.
cyl('R5 seasonal tree actual trunk',(0,4.48,.40),.19,.80,bark,h)
cyl('R5 seasonal tree grounded base',(0,4.48,.055),.70,.11,bases,h)
# Exterior real long house return/eave and raised doorway landing; all clear of existing rooted path at y~31.3.
box('R5 actual facade upper band',(0,35.,6.61),(18,.26,.54),siding,snow)
box('R5 exterior roof eave',(0,34.2,6.95),(18.6,2.26,.24),roof,snow,.022)
box('R5 exterior snow roof cap',(0,34.14,7.12),(18.6,2.23,.12),snowmat,snow,.015)
box('R5 neighboring right side return',(8.89,37.5,3.40),(.26,5.0,6.8),side,snow)
box('R5 neighboring left side return',(-8.89,37.5,3.40),(.26,5.0,6.8),side,snow)
box('R5 porch door landing',(-3.8,34.33,.23),(4.0,1.16,.44),stepm,snow,.02)
box('R5 porch lower step',(-3.8,33.49,.13),(4.16,.53,.24),stepm,snow,.018)
for x in (-5.72,-1.88):
 box('R5 porch eave post',(x,33.93,3.57),(.17,.18,6.60),trim,snow,.012)
box('R5 porch eave beam',(-3.8,33.93,6.77),(4.06,.25,.27),trim,snow,.012)
# Warm believable inside lighting, actual light sources below new ceiling; outdoors cool clear daylight.
world=s.world.node_tree.nodes.get('Background')
world.inputs['Color'].default_value=(.075,.24,.55,1);world.inputs['Strength'].default_value=.33
for n,loc,wat,color in [
 ('window key',(2,-4.3,6.65),1125,(1,.86,.68)),
 ('cool fill',(-5.9,-1.4,5.8),650,(.79,.88,1.)),
 ('ceiling bounce',(0,3.95,6.82),520,(1,.80,.59)),
 ('window key.001',(2,25,10.0),1600,(1,.92,.77)),
 ('cool fill.001',(-7,28,7.4),790,(.71,.85,1.)),
 ('ceiling bounce.001',(0,34,9),1000,(.82,.91,1.))]:
 l=O[n];l.location=loc;l.rotation_euler=(Vector((0,30 if n.endswith('.001') else 1.0,2.3))-l.location).to_track_quat('-Z','Y').to_euler()
 l.data.energy=wat;l.data.animation_data_clear()
 for f in (1,234,235,271):
  l.data.color=color if f<235 or n.endswith('.001') else (1.,.82,.57)
  l.data.keyframe_insert('color',frame=f)
 for fc in l.data.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
# Real source-motivated historical color cue in native compositor, exact source cut, not reused source pixels.
s.use_nodes=True; t=s.node_tree;t.nodes.clear();rl=t.nodes.new('CompositorNodeRLayers');hue=t.nodes.new('CompositorNodeHueSat');hue.name='Before birth / actual memory saturation';sep=t.nodes.new('CompositorNodeMixRGB');sep.blend_type='MULTIPLY';sep.name='Before birth / warm memory';sep.inputs[2].default_value=(1.,.73,.43,1);co=t.nodes.new('CompositorNodeComposite')
t.links.new(rl.outputs['Image'],hue.inputs['Image']);t.links.new(hue.outputs['Image'],sep.inputs[1]);t.links.new(sep.outputs[0],co.inputs['Image'])
for f in (1,234,235,271):
 hue.inputs['Saturation'].default_value=1.0 if f<235 else .20;hue.inputs['Saturation'].keyframe_insert('default_value',frame=f)
 sep.inputs[0].default_value=0 if f<235 else .42;sep.inputs[0].keyframe_insert('default_value',frame=f)
for fc in t.animation_data.action.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
# Source cheerful giving agency via native head acting only. Original fixed face is single Misc20 with no shape/action variants.
g=O['Grandma Head'];changes=[]
for a,b in ((1,25),(26,51),(131,167),(189,214),(235,271)):
 for f in range(a,b+1):
  s.frame_set(f);u=(f-a)/(b-a)
  old=tuple(g.rotation_euler);g.rotation_euler=(old[0]+.10*sin(pi*u),old[1]-.105*sin(pi*u),old[2]+.06*sin(2*pi*u))
  g.keyframe_insert('rotation_euler',frame=f)
  changes.append((f,old,tuple(g.rotation_euler)))
for fc in g.animation_data.action.fcurves:
 for kp in fc.keyframe_points:kp.interpolation='LINEAR'
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'R5-art-first.blend'),compress=True)
(base/'R5-art-adjustments.json').write_text(json.dumps({'prior_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'native_sha256':hashlib.sha256((base/'R5-art-first.blend').read_bytes()).hexdigest(),'actual_art_objects_added':new,'dad_role_scope':'Contextual canonical Dad only source f468–541, native f235–271, original full donor 232 object set, no role substitution or gift exchange','dad_actual_original_role_parts':232,'dad_initial_position':active,'dad_actual_initial_mesh_bounds':dad_dims,'grandma_source_intent':'Single locked original Misc20 atlas; no facial shape keys/variants. Original face pixel bytes unchanged, only gentle real head nod/tilt and source-motivated framing. Perceptual expression gate still active.','grandma_head_rows_changed':len(changes),'memory_schedule':'Native compositor factor 0/saturation1 for f1–234; factor .42/warm tint/saturation .20 only f235–271. Not source picture or post-hoc reused frame.','light_scope':'Actual warm room sources placed below new ceiling; outdoor eave and roof, clear actual planted support path.','no_render':True},ensure_ascii=False,indent=2)+'\n')
