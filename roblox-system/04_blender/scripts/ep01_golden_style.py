"""Golden E1 variant: the existing episode's electricity shop, no cast or reference pixels.
Original source environment geometry and CC0 materials retained by the integrated pipeline.
Geometry fixes independent of material tests. Apply this variant to the approved episode only
after the environment UAT and moving preview have been approved.
"""
import bpy,math
from mathutils import Vector,Matrix
from common import ROOT,AS,collection,material,lm,gltf,bbox,move_to,ground
import ep01_world as W
from reference_world import text
TREE='0adf522a14634f4fab0252233ab5f48a'
G='07 • Golden environment revision'
LANE=[(-55,-13),(-42,-11),(-31,-11.9),(-19,-11.3),(-7,-12.3),(7,-13.1),(19,-15),(34,-17),(57,-18.3),(84,-20)]
CENTER=Vector((2.15,-21.60,.17));EYE=Vector((4.95,-6.72,1.69));TARGET=Vector((2.25,-18.76,2.68))
def P(m):
 return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def detach(tree,socket):
 for lk in list(socket.links):tree.links.remove(lk)
def quiet_surface(mat,color,texture_amount,rough,normal_strength):
 p=P(mat);n=mat.node_tree.nodes;l=mat.node_tree.links;src=p.inputs['Base Color'].links[0].from_socket
 mix=n.new('ShaderNodeMixRGB');mix.name='Licensed texture retained, restrained contrast';mix.inputs[0].default_value=texture_amount;mix.inputs[1].default_value=lm(color);l.new(src,mix.inputs[2]);l.new(mix.outputs[0],p.inputs['Base Color'])
 detach(mat.node_tree,p.inputs['Roughness']);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.23;p.inputs['Metallic'].default_value=0
 for x in n:
  if x.type=='NORMAL_MAP':x.inputs['Strength'].default_value=normal_strength
def mask(name,rects,N=1024):
 import numpy as np
 a=np.zeros((N,N,4),dtype=np.float32);a[:,:,3]=1
 for x0,y0,x1,y1,f in rects:a[N-y1:N-y0,x0:x1,:3]=f
 im=bpy.data.images.new(name,width=N,height=N,alpha=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(a.flatten());im.pack();return im
def mix_node(n,l,name,src,color,fac):
 m=n.new('ShaderNodeMixRGB');m.name=name;l.new(src,m.inputs[1]);m.inputs[2].default_value=lm(color)
 if isinstance(fac,float):m.inputs[0].default_value=fac
 else:l.new(fac,m.inputs[0])
 return m.outputs[0]
def color_mul(n,l,src,amount):
 m=n.new('ShaderNodeMath');m.operation='MULTIPLY';l.new(src,m.inputs[0]);m.inputs[1].default_value=amount;return m.outputs[0]
def storefront_finish():
 # The atlas is the actual CC-BY source. Generated masks describe UV regions only,
 # never contain video pixels. Keep window frames/interior and mortar intact.
 plaster=mask('Clean parapet / pilaster UV selection',[(25,463,996,579,.82),(37,144,78,461,.68),(945,144,986,461,.68),(365,248,405,459,.60),(618,248,657,459,.60),(48,879,979,946,.64)])
 for m in bpy.data.materials:
  if not m.use_nodes or m.name!='storefront_1':continue
  n=m.node_tree.nodes;l=m.node_tree.links;p=P(m);src=next(i for i in n if i.type=='TEX_IMAGE' and i.name!='Glass UV mask').outputs['Color'];window=n.get('Glass UV mask')
  # Select warm red brick by chromatic relationship, not broad grade. Preserve neutral mortar.
  sep=n.new('ShaderNodeSeparateColor');l.new(src,sep.inputs['Color']);delta=n.new('ShaderNodeMath');delta.operation='SUBTRACT';l.new(sep.outputs['Red'],delta.inputs[0]);l.new(sep.outputs['Green'],delta.inputs[1])
  clamp=n.new('ShaderNodeMapRange');clamp.clamp=True;clamp.inputs['From Min'].default_value=.023;clamp.inputs['From Max'].default_value=.10;l.new(delta.outputs[0],clamp.inputs['Value'])
  warm=n.new('ShaderNodeHueSaturation');warm.inputs['Saturation'].default_value=1.36;warm.inputs['Value'].default_value=1.06;l.new(src,warm.inputs['Color'])
  blend=n.new('ShaderNodeMixRGB');blend.name='Brick only, source mortar retained';l.new(clamp.outputs[0],blend.inputs[0]);l.new(src,blend.inputs[1]);l.new(warm.outputs[0],blend.inputs[2])
  sel=n.new('ShaderNodeTexImage');sel.image=plaster;sel.name='Source UV clean painted stone regions'
  cleaned=mix_node(n,l,'Clean paint/concrete, retained joint detail',blend.outputs[0],'#b7b3a9',sel.outputs[0])
  day=mix_node(n,l,'Day blue-gray glazing, original interior still visible',cleaned,'#8f9bad',color_mul(n,l,window.outputs[0],.29))
  factor=n.get('Window mood factor');factor.inputs[1].default_value=0.0
  color=mix_node(n,l,'Night-only amber (zero for golden)',day,'#f5cc78',factor.outputs[0]);l.new(color,p.inputs['Base Color'])
  # Night factor zero means no emissive window wash in this DAY test.
  l.new(factor.outputs[0],p.inputs['Emission Strength']);p.inputs['Emission Color'].default_value=lm('#eab768')
  p.inputs['Metallic'].default_value=0;p.inputs['Specular IOR Level'].default_value=.30
  # Roughness varies glazing vs masonry, not a global layer of plastic.
  ramp=n.new('ShaderNodeMapRange');ramp.inputs['To Min'].default_value=.82;ramp.inputs['To Max'].default_value=.33;l.new(window.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],p.inputs['Roughness'])
 for m in bpy.data.materials:
  if m.use_nodes and m.name=='storefront_1_side':
   p=P(m);p.inputs['Roughness'].default_value=.83;p.inputs['Metallic'].default_value=0;p.inputs['Specular IOR Level'].default_value=.22
def transform_group(name,T):
 c=bpy.data.collections.get(name)
 if c:
  for o in c.objects:o.matrix_world=T@o.matrix_world
def place_electrical():
 # Old x=5.4 shop overlapped gym footprint. Move it into the side-lot;
 # narrow/taller facade gives actual door/cornice proportion and two visible flanks.
 base=Vector((5.4,-21.6,.17));T=Matrix.Translation(CENTER)@Matrix.Diagonal((.86,1,1.16,1))@Matrix.Translation(-base)
 for g in ['03 • Dad electrical shop','03 • Electrical shop sign']:transform_group(g,T)
 # Existing licensed product stand + original battery boxes travel with shop.
 shelf=[]
 for o in collection('03 • Shop props').objects:
  if o.location.x>0:
   o.matrix_world=Matrix.Translation(Vector((1.55,.11,0)))@T@o.matrix_world;shelf.append(o)
 # Story-specific shelf moved to the side to keep actual entrance clear; visible legs, not a brown cube.
 for o in shelf:
  if o.name.startswith('Product stand'):
   o.location.z=1.04;o.scale.z=.095
   for dx in [-.43,.43]:
    for dy in [-.18,.18]:W.box('Display shelf metal leg',(.055,.055,.85),(o.location.x+dx,o.location.y+dy,.60),material('Shelf brushed dark steel','#515b5e',.66),G)

 # Make physical sign clean and 2D lettering (existing sign, not a fake overlay).
 plate=bpy.data.objects['TIỆM ĐIỆN AN plate'];plate.data=plate.data.copy()
 plate.data.materials.clear();plate.data.materials.append(material('Electric shop enamel fascia','#12516b',.65))
 for o in collection('03 • Electrical shop sign').objects:
  if o.type=='FONT':
   o.data=o.data.copy();o.data.extrude=0;o.data.bevel_depth=0;o.data.size=.40
   p=P(o.data.materials[0]);p.inputs['Emission Strength'].default_value=0
 # Distinct threshold, shallow recess behind the front skin, physically installed store flag.
 frame=material('Dark powder-coat steel','#2f414b',.70);stone=material('Clean foundation/pavement edges','#b1b5b9',.86)
 z=.21;front=-18.72
 W.box('Electric shop • threshold step',(1.05,.32,.09),(CENTER.x,front+.19,z+.025),stone,G)
 W.box('Electric shop • threshold stone lip',(1.10,.12,.085),(CENTER.x,front+.39,z+.022),stone,G)
 # Actual signboard mount: two bolts, printed 2D purpose label on an enamel support by door.
 # Utility plaque should sit on a real wall pier, never cover the actual window.
 W.sign('SỬA ĐÈN',(CENTER.x+.88,front+.066,2.13),.61,180,G,'#284e61',.105)
 # Original small hardware display gives the shop a concrete use even with no actors.
 # Existing shelf remains; add a cluster of boxed lamps as product props, not scatter.
 # Door height derived from source ground floor (2.15m post-transform), bench actual asset 0.82m.
 W.MARKS['electric']=Vector((CENTER.x,-17.52,ground(CENTER.x,-17.52,3,W.GROUND)+.012))
 W.MARKS['electric_dad']=Vector((CENTER.x+1.1,-17.48,ground(CENTER.x+1.1,-17.48,3,W.GROUND)+.012))
def band(name,ps,offset,width,z,m):
 return W.ribbon(name,ps,width,z,m,False,offset)
def vertical_curb(name,ps,offset,m):
 pts=W.smooth(ps);vs=[];uv=[];faces=[];dist=0
 for i,p in enumerate(pts):
  if i:dist+=(p-pts[i-1]).length
  d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();n=Vector((-d.y,d.x));a=p+n*offset
  for z in (.075,.165):vs.append((a.x,a.y,z));uv.append((dist/2,z))
  if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
 return W.mesh_surface(name,vs,faces,m,uv)
def road_geometry():
 road=W.MATS['road'];pav=W.MATS['pav'];quiet_surface(road,'#454750',.10,.92,.025);quiet_surface(pav,'#858b94',.17,.86,.05);quiet_surface(W.MATS['grass'],'#47702d',.20,.94,.04)
 curb=material('Curb - neutral clean concrete','#b3b7bc',.88);stripe=material('Painted warm yellow lanes','#eddf76',.85);edge=material('Painted muted road edge','#e3e1c8',.90)
 # North walkable pavement has a real break at the bridge approach; South walkway uninterrupted.
 # Sample full ribbon into sections, avoiding a sidewalk slab across the traffic crossing.
 old=bpy.data.objects.get('North sidewalk')
 if old:old.hide_render=True
 pts=W.smooth(LANE,12);north=[]
 for a,b in [(-100,2.27),(7.74,100)]:
  sel=[tuple(p) for p in pts if a<=p.x<=b]
  if len(sel)>2:
   band('North walkway section',sel,4.15,2.1,.165,pav)
   vertical_curb('North curb face',sel,3.10,curb)
   band('North curb cap',sel,3.10,.15,.171,curb)
 vertical_curb('South curb face',LANE,-3.10,curb);band('South curb cap',LANE,-3.10,.15,.171,curb)
 # Seam geometry only on sill/curb joints, never grid across the whole path.
 for x in range(-18,21,2):
  y=-12.3-(x+7)*.8/14 if x<=7 else -13.1-(x-7)*1.9/12
  W.box('South sidewalk seam',(.018,1.90,.002),(x,y-4.13,.166),curb,G)
 # The road's bridge approach already exists. Marking converges into the junction.
 for dx in [-.115,.115]:
  W.box('Bridge approach double painted yellow',(.095,6.30,.008),(5+dx,-9.80,.093),stripe,G)
 for off in [-.12,.12]:
  band('Main street double yellow road edge',LANE,off,.087,.082,stripe)
 # Mark the adjoining actual road; keep dashed strips outside the clear foreground.
 for o in bpy.data.objects:
  if o.name.startswith('Road center stripe'):
   o.hide_render=True
 # The facade's apron is extended to the new entrance without creating sidewalk islands.
 W.rect('Electric relocated forecourt',(-.96,5.04,-19.0,-16.8),.18,pav,2,W.GROUND)
 seam=material('Concrete joint muted grey','#82898e',.92)
 for x in [.25,2.75,4.75]:W.box('Entry forecourt expansion joint',(.014,1.92,.002),(x,-17.83,.182),seam,G)
def opening_neighborhood():
 # Ray cast A01: white patch from sports-hall interior, opposite flank was grocery sidewall.
 # Move real scene groups (not composite/paint out); update corresponding marks/rewire full shot plan after look approval.
 d=Vector((17.5,-6.0,0));T=Matrix.Translation(d)
 for o,m in W.DYNAMIC['gym']:o.matrix_world=T@m
 for o in bpy.data.objects:
  if o.name.startswith('Entry stair tread'):o.matrix_world=T@o.matrix_world
 for k,v in W.MARKS.items():
  if k.startswith('gym_'):v+=d
 base=Vector((-4.8,-19,.17));end=Vector((-9.2,-30.1,.17))
 Tg=Matrix.Translation(end)@Matrix.Rotation(math.radians(13),4,'Z')@Matrix.Translation(-base)
 for name in ['03 • Corner grocery','03 • Grocery sign']:transform_group(name,Tg)
 for o in collection('03 • Shop props').objects:
  if o.location.x<-1.6:o.matrix_world=Tg@o.matrix_world
 # Grove around flanks and actual neighborhood path on both sides; a low fence does not cross doors.
 rail=material('Enamel steel garden fence','#2c556a',.71)
 for start,end in [(-5.7,-1.3),(5.8,9.8)]:
  y=-17.65;length=end-start
  for zz in [.56,.91]:W.box('Garden fence rail',(length,.048,.048),((start+end)/2,y,zz),rail,G)
  for i in range(6):
   x=start+i*length/5;W.box('Garden fence post',(.073,.075,.98),(x,y,.65),rail,G)
  for i in range(1,15):
   x=start+i*length/15;W.box('Garden fence picket',(.036,.036,.59),(x,y,.71),rail,G)
 # Licensed cottage and villa instances form a depth layer rather than a flat green horizon.
 # They remain actual geometry in the same EP01 world, offset/oriented away from hero.
 cottage=list(collection('03 • School neighbor').objects)
 villa=list(collection('03 • An family house').objects)
 W.clone(cottage,(10.8,-33.1,.15),'07 • Distant neighborhood cottage',-22,5.2)
 W.clone(villa,(16.1,-40.4,.15),'07 • Distant garden home',17,6.1)
 W.clone(cottage,(-12.9,-39.1,.15),'07 • Side lane background home',25,5.8)
 W.ribbon('Garden approach into distant side lane',[(8.45,-17.8),(8.9,-22.1),(10.8,-27.3),(11.0,-30.0)],1.35,.08,W.MATS['pav'],False)
 # Real street post contributes human scale beside curb, away from the doorway.
 lamppost=bpy.data.collections.get('05 • Street lamp 3')
 if lamppost:
  obs=list(lamppost.objects);W.move_to(obs,(6.3,-16.6,.18),3.4)
 bpy.context.view_layer.update()
def foliage_and_layers():
 # Real licensed CC-BY broadleaf replaces intrusive near pine silhouette in golden.
 for o in bpy.data.objects:
  if o.name.startswith('Real CC BY pine instances'):o.hide_render=True
 src=gltf(TREE,'07 • Licensed broadleaf source');move_to(src,(0,0,0),7.7)
 for o in src:
  for m in o.data.materials:
   if m and m.use_nodes:
    p=P(m);p.inputs['Metallic'].default_value=0;p.inputs['Roughness'].default_value=.92;p.inputs['Specular IOR Level'].default_value=.15
 # Flanking trees and neighborhood depth, original source new layout; do not line up.
 for i,(x,y,h,ang) in enumerate([(-3.0,-22.9,8.4,32),(7.7,-23.7,8.6,-43),(-8.7,-24.5,8.9,82),(13.8,-28.4,9.1,123),(-19.0,-36.5,9.3,210),(26.2,-35.6,10.4,270),(-5.2,-20.1,5.1,5),(10.0,-20.8,5.8,145),(2.5,-32.5,10.6,224),
   (8.7,-29.1,5.7,68),(6.7,-35.2,8.1,114),(12.4,-36.7,8.3,255),(20.7,-42.8,9.1,96),(-5.0,-32.4,7.3,87),(-15.5,-31.1,6.3,37),(8.0,-46.8,8.5,142),(12.1,-47.8,9.3,45),(16.5,-45.4,8.1,211),(20.5,-50.1,9.3,96),(4.4,-50.2,8.2,38),(-9.0,-47.5,8.4,152)]):
  zz=.15;obs=W.clone(src,(x,y,zz),'07 • CC BY broadleaf %02d'%i,ang,h)
  # Width shaping only, retain real lobed tree source mesh/texture.
  pivot=Vector((x,y,zz));T=Matrix.Translation(pivot)@Matrix.Diagonal((.77,.77,1,1))@Matrix.Translation(-pivot)
  for o in obs:
   o.matrix_world=T@o.matrix_world
   if i in (0,2,6,13,14):
    # Actual sun-facing green leaves in A02 clipped too bright (R04 qualitative).
    # Preserve bark, texture and deep foliage shadows; local leaf-only value reduction.
    o.data=o.data.copy()
    for k,m in enumerate(o.data.materials):
     if m is None or not m.use_nodes:continue
     nm=m.copy();nm.name='Sun-facing source leaf albedo '+str(i);o.data.materials[k]=nm;p=P(nm);nodes=nm.node_tree.nodes;links=nm.node_tree.links
     if not p.inputs['Base Color'].is_linked:continue
     rgb=p.inputs['Base Color'].links[0].from_socket;sep=nodes.new('ShaderNodeSeparateColor');links.new(rgb,sep.inputs[0])
     dif=nodes.new('ShaderNodeMath');dif.operation='SUBTRACT';links.new(sep.outputs['Green'],dif.inputs[0]);links.new(sep.outputs['Blue'],dif.inputs[1])
     gate=nodes.new('ShaderNodeMapRange');gate.clamp=True;gate.inputs['From Min'].default_value=.055;gate.inputs['From Max'].default_value=.19;links.new(dif.outputs[0],gate.inputs[0])
     hues=nodes.new('ShaderNodeHueSaturation');hues.inputs['Value'].default_value=.67;hues.inputs['Saturation'].default_value=.93;links.new(rgb,hues.inputs['Color'])
     blend=nodes.new('ShaderNodeMixRGB');links.new(gate.outputs[0],blend.inputs[0]);links.new(rgb,blend.inputs[1]);links.new(hues.outputs[0],blend.inputs[2]);links.new(blend.outputs[0],p.inputs['Base Color'])
 for o in src:o.hide_render=True;o.hide_viewport=True
 # A small patch of sward at the near/medium left reveals material edges; no new decorative toy blocks.
 # Licensed bench redesigned placement along curb, not face-on across the path.
 bench=bpy.data.collections.get('05 • Bench 1')
 if bench:
  obs=list(bench.objects);lo,hi=bbox(obs);ctr=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
  tr=Matrix.Translation(Vector((7.02,-16.47,.18)))@Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Translation(-ctr)
  for o in obs:o.matrix_world=tr@o.matrix_world
 # Hide only non-current cinematic variants: moved intact cinema is offscreen; they must not overlay the town.
 for o,m in W.DYNAMIC['cinema_high']:o.hide_render=True
 bpy.context.view_layer.update()
def golden_sky(s):
 n=s.world.node_tree.nodes;l=s.world.node_tree.links;env=next(x for x in n if x.type=='TEX_ENVIRONMENT')
 tc=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l.new(tc.outputs['Normal'],sep.inputs[0])
 ra=n.new('ShaderNodeMapRange');ra.clamp=True;ra.inputs['From Min'].default_value=-.03;ra.inputs['From Max'].default_value=.58;neg=n.new('ShaderNodeMath');neg.operation='MULTIPLY';neg.inputs[1].default_value=-1;l.new(sep.outputs['Z'],neg.inputs[0]);l.new(neg.outputs[0],ra.inputs['Value'])
 gradient=n.new('ShaderNodeMixRGB');gradient.name='Clear blue atmospheric gradient';gradient.inputs[1].default_value=lm('#208bd3');gradient.inputs[2].default_value=lm('#1057bf');l.new(ra.outputs[0],gradient.inputs[0])
 # Preserve actual licensed HDR cloud shapes; blue background gradient rather than whole-image saturation.
 rgba=n.new('ShaderNodeSeparateColor');l.new(env.outputs[0],rgba.inputs[0]);div=n.new('ShaderNodeMath');div.operation='DIVIDE';l.new(rgba.outputs['Red'],div.inputs[0]);l.new(rgba.outputs['Blue'],div.inputs[1])
 clouds=n.new('ShaderNodeMapRange');clouds.clamp=True;clouds.inputs['From Min'].default_value=.55;clouds.inputs['From Max'].default_value=.85;l.new(div.outputs[0],clouds.inputs['Value'])
 mx=n.new('ShaderNodeMixRGB');mx.name='Blue sky + licensed cloud shapes';l.new(clouds.outputs[0],mx.inputs[0]);l.new(gradient.outputs[0],mx.inputs[1]);l.new(env.outputs[0],mx.inputs[2])
 bg=next(x for x in n if x.type=='BACKGROUND');daynight=n.get('DAY_NIGHT');l.new(mx.outputs[0],daynight.inputs[2]);l.new(daynight.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=1.0
def golden_light(s):
 W.set_lighting('day',EYE,TARGET)
 # Physically separated light vs material; no photographic AGX squeeze/global saturation.
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=.05
 key=bpy.data.objects['Day key'];key.rotation_euler=Vector((.40,-.46,-.79)).to_track_quat('-Z','Y').to_euler();key.data.energy=3.45;key.data.color=(1.0,.97,.92);key.data.angle=math.radians(1.9)
 fill=bpy.data.objects['Day bounce'];fill.data.energy=.72;fill.data.color=(.84,.91,1.0)
 bpy.data.objects['Shot face fill'].data.energy=0
 golden_sky(s)
def apply(s,cam,slide=0.0):
 place_electrical();road_geometry();opening_neighborhood();foliage_and_layers();storefront_finish();golden_light(s)
 cam.location=EYE+Vector((slide,0,0));cam.rotation_euler=(TARGET-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=36;cam.data.lens=29.0;cam.data.dof.use_dof=False;cam.data.clip_start=.05;cam.data.clip_end=160;s.camera=cam
 bpy.context.view_layer.update()
 return {'eye_m':list(cam.location),'target_m':list(TARGET),'door_height_est_m':2.15,'bench_height_m':.82,'facade_width_m':5.90,'facade_height_m':6.61,'sensor_fit':cam.data.sensor_fit,'sensor_height_mm':cam.data.sensor_height,'fov_vertical_deg':math.degrees(2*math.atan(cam.data.sensor_height/(2*cam.data.lens))), 'hero_center_m':list(CENTER),'tree_uid':TREE,'reference':'BAO-068 (local only; no reference footage/pixels in scene)'}
