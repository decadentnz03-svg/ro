"""Promote the A04 golden style to the full EP01 world. No new scene/pipeline.
Physical relocation transforms affect props, anchor points, light bookmarks and shot camera
keys together so the story remains continuous. Recolor asset-local materials, never the whole image.
"""
import bpy,math
from mathutils import Vector,Matrix
from common import collection,ground,material,lm,bbox
import ep01_world as W
import ep01_golden_style as G
from reference_world import pbr
GYM_D=Vector((17.5,-6.0,0));SCHOOL_D=Vector((19.0,0,0));BATH_D=Vector((40,-10,0))
GROCERY_T=Matrix.Translation(Vector((-9.2,-30.1,.17)))@Matrix.Rotation(math.radians(13),4,'Z')@Matrix.Translation(Vector((4.8,19,-.17)))
DAD_T=Matrix.Translation(G.CENTER)@Matrix.Diagonal((.86,1,1.16,1))@Matrix.Translation(Vector((-5.4,21.6,-.17)))
def move_group(name,T):
 c=bpy.data.collections.get(name)
 if c:
  for o in c.objects:o.matrix_world=T@o.matrix_world
def mark(key,loc,snap=True):
 q=Vector(loc)
 if snap:
  try:q.z=ground(q.x,q.y,z_start=max(3,q.z+1),collection_name=W.GROUND)+.012
  except ValueError:pass
 W.MARKS[key]=q
 ob=bpy.data.objects.get('Anchor • '+key)
 if ob:ob.location=q
def shift_mark(key,d,snap=True):mark(key,W.MARKS[key]+d,snap)
def local_recolor(group,tint,paint=None,brick_hue=None):
 """Keep legal source's actual texture, UV and asset, with asset-local print/stone variations."""
 c=bpy.data.collections.get(group)
 if not c:return
 mats={}
 for ob in c.objects:
  if ob.type!='MESH':continue
  ob.data=ob.data.copy()
  for k,m in enumerate(ob.data.materials):
   if m is None or not m.use_nodes:continue
   if m.name not in mats:
    m2=m.copy();m2.name=group+' • material variation '+m.name;n=m2.node_tree.nodes;l=m2.node_tree.links;p=next((x for x in n if x.type=='BSDF_PRINCIPLED'),None)
    if p:
     clean=n.get('Clean paint/concrete, retained joint detail')
     brick=n.get('Brick only, source mortar retained')
     if clean and paint:clean.inputs[2].default_value=lm(paint)
     if brick and brick_hue is not None and brick.inputs[2].is_linked:
      hsv=brick.inputs[2].links[0].from_node
      if hsv.type=='HUE_SAT':hsv.inputs['Hue'].default_value=brick_hue
     if not clean:
      # Subtle per-house tex tint, not a wash applied across the whole scene.
      if p.inputs['Base Color'].is_linked:
       src=p.inputs['Base Color'].links[0].from_socket;mx=n.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.38;mx.inputs[2].default_value=tint
       l.new(src,mx.inputs[1]);l.new(mx.outputs[0],p.inputs['Base Color'])
      else:
       old=p.inputs['Base Color'].default_value;p.inputs['Base Color'].default_value=tuple(old[i]*(.62+.38*tint[i]) for i in range(3))+(old[3],)
     p.inputs['Specular IOR Level'].default_value=min(.35,p.inputs['Specular IOR Level'].default_value)
    mats[m.name]=m2
   ob.data.materials[k]=mats[m.name]
def improve_gym():
 # Retain actual sports hall mesh/hoops, actual wood CC0, matte wall and calm storm interior.
 floor=bpy.data.materials.get('Real gym hardwood • CC0')
 if floor:
  p=G.P(floor);p.inputs['Specular IOR Level'].default_value=.20
  for n in floor.node_tree.nodes:
   if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=.18
 for name in ['Gym warm neutral plaster','Gym warm wood lower panel']:
  mat=bpy.data.materials.get(name)
  if mat:
   p=G.P(mat);p.inputs['Roughness'].default_value=.82;p.inputs['Specular IOR Level'].default_value=.18
 # Warm, diffuse lighting; prevent the old circular spotlight glare on painted walls.
 for name,(o,e) in list(W.LIGHTS.items()):
  if name.startswith('Gym window'):
   o.data.shadow_soft_size=1.0;W.LIGHTS[name]=(o,e*.57)
  elif name.startswith('Gym soft ceiling'):
   o.data.size=6.4;W.LIGHTS[name]=(o,e*.94)
 # Real licensed park benches used as seating along the perimeter; not character-shaped scenery.
 proto=bpy.data.collections.get('05 • Bench 1')
 if proto:
  obs=list(proto.objects)
  for i,(xx,yy) in enumerate([(W.GYM_BASE.x+6.45,W.GYM_BASE.y-5.0),(W.GYM_BASE.x+6.45,W.GYM_BASE.y+0.6)]):
   new=W.clone(obs,(xx,yy,W.GYM_BASE.z),'04 • Hall seating CC BY '+str(i),90,.82)
   for o in new:
    for c in list(o.users_collection):c.objects.unlink(o)
    collection(W.GYM).objects.link(o)
 # Actual teacher desk top, physical UV wood grain. Existing small original story cup remains.
 if floor:
  tb=next((o for o in collection(W.GYM).objects if o.name.startswith('Teacher table top')),None)
  if tb:
   tb.data=tb.data.copy();tb.data.materials.clear();tb.data.materials.append(floor)
   uv=tb.data.uv_layers.active or tb.data.uv_layers.new()
   for poly in tb.data.polygons:
    poly.material_index=0;dims=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(poly.normal[j]))]
    for li in poly.loop_indices:
     v=tb.data.vertices[tb.data.loops[li].vertex_index].co;uv.data[li].uv=(v[dims[0]]*tb.scale[dims[0]]/1.4,v[dims[1]]*tb.scale[dims[1]]/1.4)
def apply(s,cam,cameras):
 # Reuse exactly the world/style stages proven by GH A04, except where complete map needs extra set depth.
 G.place_electrical();G.road_geometry();G.opening_neighborhood();G.foliage_and_layers();G.storefront_finish()
 s['ep01_style_A04']=True
 G.golden_light(s)
 # Retain original pine instances along river/ridge but not colliding near golden storefront.
 pines=bpy.data.objects.get('Real CC BY pine instances')
 if pines:
  old=pines.data;pts=[tuple(v.co) for v in old.vertices if not (-12<v.co.x<16 and v.co.y<-13)]
  me=bpy.data.meshes.new('Original pine locations excluding revised neighborhood');me.from_pydata(pts,[],[]);me.update();pines.data=me;pines.hide_render=False
 # Gym physically adjacent to school: move real school group as well, avoid intersection and film-set bathroom.
 for name in ['03 • School real exterior','03 • School sign']:move_group(name,Matrix.Translation(SCHOOL_D))
 # Local QA ray cast found the original school-neighbor clone blocks relocated entrance.
 move_group('03 • School neighbor',Matrix.Translation(Vector((65,-6,0))))
 move_group('06 • Bathroom',Matrix.Translation(BATH_D))
 for name in ['Bathroom tiled floor','Bathroom lamp']:
  ob=bpy.data.objects.get(name)
  if ob:ob.location+=BATH_D
 shift_mark('bath_mother',BATH_D,False)
 
 # Physically add the gym-to-street access and school forecourt; no hovering path.
 W.rect('Revised gym access court',(22.4,39.9,-27.2,-21.1),.185,W.MATS['pav'],2,W.GROUND)
 W.rect('School walkway east',(39.9,92.2,-24.1,-19.5),.183,W.MATS['pav'],2,W.GROUND)
 W.rect('Relocated grocery entry pavement',(-12.6,-6.0,-27.7,-24.9),.18,W.MATS['pav'],2,W.GROUND)
 bpy.context.view_layer.update()
 for k in ['school_entrance','guard','grandma','child_school']:shift_mark(k,GYM_D)
 for k in ['grocery','grocery_friend']:mark(k,GROCERY_T@W.MARKS[k])
 # Re-seed all moving gym transforms at new home. Destination on ridge unchanged.
 W.GYM_BASE+=GYM_D
 for k,v in W.MARKS.items():
  if k.startswith('gym_'):
   ob=bpy.data.objects.get('Anchor • '+k)
   if ob:ob.location=v
 # Correct real point-light positions when shops move.
 for n,T in [('Grocery glow',GROCERY_T),('Dad shop glow',DAD_T)]:
  if n in W.LIGHTS:W.LIGHTS[n][0].matrix_world=T@W.LIGHTS[n][0].matrix_world
 improve_gym()
 W.bookmark('gym',[o for c in [collection(W.GYM),collection(W.GYMOUT)] for o in c.objects]+[o for o,e in W.LIGHTS.values() if o.name.startswith('Gym')])
 # Each duplicate building retains UV and source; chosen local colour families reflect its purpose.
 local_recolor('03 • Corner grocery',(1,.90,.82,1),paint='#c8b49b',brick_hue=.47)
 local_recolor('03 • Ridge bakery',(1,.86,.74,1),paint='#c9bba1',brick_hue=.54)
 for n,t in [('03 • West house',(1,.88,.73,1)),('03 • House behind lane',(.83,.94,1,1)),('03 • Side road home',(.90,1,.85,1)),('03 • Ridge home west',(1,.91,.82,1)),('03 • Ridge home middle',(.86,.95,1,1)),('03 • Ridge home east',(.9,1,.86,1)),('03 • Distant neighborhood cottage',(1,.9,.82,1))]:local_recolor(n,t)
 # Camera/anchor remapping is deterministic, preserves shot names and exact word clock.
 for key,T in [('grocery',GROCERY_T),('dad',DAD_T),('bath',Matrix.Translation(BATH_D))]:
  eye,tar,lens,relative=cameras[key];e=T@Vector(eye);t=T@Vector(tar)
  if key in ('grocery','dad'):e.z=max(1.92,min(e.z,2.15));t.z=max(1.32,min(t.z,1.65))
  cameras[key]=(tuple(e),tuple(t),lens,relative)
 cameras['grocery']=((-10.4,-22.5,2.05),(-10.5,-26.1,1.45),29,False)
 rel=['grandma','schoolentry','gymwide','clock','courtflood','guard','splashstep','cry','balcony','gymdad','gymwindow','gymdark','giantwindow','crowdhug','liftwide','lifttrack','cup']
 for key in rel:
  eye,tar,lens,relative=cameras[key];cameras[key]=(tuple(Vector(eye)+GYM_D),tuple(Vector(tar)+GYM_D),lens,relative)
 eye,tar,lens,relative=cameras['viewhill'];cameras['viewhill']=(tuple(Vector(eye)+GYM_D),tar,lens,relative)
 cameras['rainwide']=((16,-5,9.5),(33,-25,3.6),27,False);cameras['schoolgeo']=((24,-4,11.2),(43,-28,3.9),27,False);cameras['floodmorning']=((15,-1,10),(33,-25,3),29,False)
 # Eye-level standard dialogue. Deliberate story aerials/monster scale/clock are separate.
 for k in ['home','twoshot_home','empty_an','dadplot','grandma','schoolentry','guard','cinema','empty','emptydetail']:
  eye,t,lens,rel=cameras[k];cameras[k]=((eye[0],eye[1],min(eye[2],2.25)),t,lens,rel)
 cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.dof.use_dof=False
 bpy.context.view_layer.update()
 return {'style':'A04 promoted','geometry_transform_gym':list(GYM_D),'geometry_transform_school':list(SCHOOL_D),'geometry_transform_bath':list(BATH_D),'per_asset_local_recolor':9}
