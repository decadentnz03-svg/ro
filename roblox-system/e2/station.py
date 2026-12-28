"""EP02 place/portal extension; run with shared Blender 4.3.2 pipeline. No private input or old town."""
import argparse,json,math,os,random,sys
from pathlib import Path
BASE=Path(__file__).resolve().parent;ROOT=BASE.parent
sys.path.insert(0,str(ROOT/'04_blender/scripts'))
import bpy
from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view
from common import collection,cube,material,ground,gltf,move_to,bbox,relocate,camera,camera_clear
from reference_world import rotate,pbr,surface,text,cyl
import world as common_world
from lighting import look
from build_full import render_settings
from animation import camera_path,mark_shots
from rigs import FK,pose
RAD=math.radians
S= 'a8c64b5719564007838493cf12960f31'
PINE='dc3fbd9205cf4027a4455d1f415e0478'
G='EP02 • platform/verified walk surfaces'
M={}
def mat(k,h,r=.6,metal=0):
 if k not in M:
  M[k]=material(k,h,r);M[k].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metal
 return M[k]
def block(n,s,p,m,g='EP02 • Original set dressing',bev=0):
 o=cube(n,s,p,m,g)
 if bev:
  mod=o.modifiers.new('Chamfered edges','BEVEL');mod.width=bev;mod.segments=2
  no=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def flat(t,pos,size,color):
 o=text(t,pos,size,color,group='EP02 • Flat printed lettering');o.data.extrude=0;o.data.bevel_depth=0;return o
def sphere(n,at,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=at);o=bpy.context.object;o.name=n;o.scale=scale;[setattr(poly,'use_smooth',True) for poly in o.data.polygons];o.data.materials.append(m);relocate(o,collection('EP02 • Original set dressing'));return o
def parent(o,p):
 world=o.matrix_world.copy();o.parent=p;o.matrix_world=world;return o
def empty(n,at):
 o=bpy.data.objects.new(n,None);collection('EP02 • Original set dressing').objects.link(o);o.location=at;bpy.context.view_layer.update();return o
def lamp(n,at,target,power,col,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size;o=bpy.data.objects.new(n,d);collection('Lighting').objects.link(o);o.location=at;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def chain_mesh(name,components,m,group='EP02 • Original set dressing'):
 # One mesh for repeated geometric detail, bounded scene compilation time.
 verts=[];faces=[];unit=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
 for (x,y,z),(sx,sy,sz) in components:
  first=len(verts);verts.extend((x+a*sx/2,y+b*sy/2,z+c*sz/2) for a,b,c in unit);faces.extend(tuple(first+k for k in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(3,0,4,7)])
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);collection(group).objects.link(o);me.materials.append(m);return o
def actor(n,at,jacket,face_yaw=0):
 # Independently authored block cast with compatible shared FK names; all mesh and faces are original.
 skin=mat('Honey skin','#df9d72');hair=mat('Side swept soft black','#352d31');pants=mat('Denim','#304766');shoe=mat('White canvas','#f1e9cf');co=collection('Actor • '+n)
 ad=bpy.data.armatures.new(n);arm=bpy.data.objects.new('Rig • '+n,ad);co.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 seg={'Head':((0,0,1.29),(0,0,1.83),None)}
 for side,sgn in [('L',1),('R',-1)]:
  x=sgn*.36;leg=sgn*.144
  for bn,h,t,pa in [('Upperarm',(x,0,1.27),(x,0,.99),None),('Lowerarm',(x,0,.99),(x,0,.76),'Upperarm'),('Hand',(x,0,.76),(x,0,.65),'Lowerarm'),('Upperleg',(leg,0,.77),(leg,0,.42),None),('Lowerleg',(leg,0,.42),(leg,0,.12),'Upperleg'),('Foot',(leg,0,.12),(leg,.11,.07),'Lowerleg')]:seg[bn+'.'+side]=(h,t,pa+'.'+side if pa else None)
 for bn,(h,t,pa) in seg.items():
  b=ad.edit_bones.new(bn);b.head=h;b.tail=t
  if pa:b.parent=ad.edit_bones[pa]
 bpy.ops.object.mode_set(mode='OBJECT');assert set(FK)==set(seg)
 def part(label,size,loc,ma,bn=None,be=.025):
  o=block(n+' '+label,size,loc,ma,co.name,be);bpy.context.view_layer.update();mw=o.matrix_world.copy();o.parent=arm
  if bn:o.parent_type='BONE';o.parent_bone=bn
  bpy.context.view_layer.update();o.matrix_world=mw;return o
 j=mat('Jacket '+jacket,jacket);part('jacket',(.59,.34,.58),(0,0,1.02),j)
 part('collar white',(.3,.04,.11),(0,.169,1.25),shoe);part('zip',(.025,.018,.43),(0,.178,1.00),shoe)
 part('head',(.48,.42,.44),(0,0,1.52),skin,'Head',.065);part('hair',(.52,.46,.165),(0,-.015,1.72),hair,'Head',.047);part('fringe',(.25,.065,.1),(-.13,.197,1.65),hair,'Head',.022)
 for x in (-.105,.105):part('ink eye',(.036,.012,.05),(x,.211,1.55),hair,'Head',.008)
 part('smile',(.105,.012,.018),(0,.214,1.439),hair,'Head',.003)
 for side,sgn in [('L',1),('R',-1)]:
  x=sgn*.39
  for lab,sz,z,m,bn in [('sleeve',(.215,.29,.32),1.125,j,'Upperarm'),('cuff',(.205,.28,.16),.891,j,'Lowerarm'),('hand',(.20,.24,.15),.745,skin,'Hand')]:part(lab,sz,(x,0,z),m,bn+'.'+side)
  x=sgn*.147
  for lab,sz,y,z,m,bn in [('denim',(.255,.30,.36),0,.585,pants,'Upperleg'),('denim hem',(.252,.296,.29),0,.275,pants,'Lowerleg'),('sneaker',(.267,.37,.14),.03,.07,shoe,'Foot')]:part(lab,sz,(x,y,z),m,bn+'.'+side)
 arm.location=at;arm.rotation_euler.z=RAD(face_yaw);return arm
def rails():
 bed=mat('Gravel','#6c686a');dark=mat('Sleepers','#554338');steel=mat('Rail steel','#8f9695',.35,.64);rust=mat('Rail web','#806148')
 # Put track between two proper platforms; rails converge toward actual tunnel of pines.
 surface('Rail bed',(0,2.55,-.02),80,3,bed,2,G)
 chain_mesh('Sleepers in repeating perspective',[((i*.59,2.55,.027),(.19,2.18,.10)) for i in range(-59,60)],dark)
 for y in (1.82,3.28):
  block('Rail foot',(78,.16,.035),(0,y,.103),steel);block('Rail web',(78,.055,.09),(0,y,.16),rust);block('Rail crown',(78,.105,.04),(0,y,.22),steel)
def station():
 groundmat=pbr('concrete_pavement_02','CC0 platform stone',tint=(.89,.91,.94,1));grass=pbr('leafy_grass','CC0 grassy verge',tint=(.72,1.05,.60,1))
 surface('Continuous grass',(0,10,-.16),124,100,grass,2.5,G)
 for y,d in [(-1.8,6.6),(6.65,7.0)]:
  surface('Platform pavers',(0,y,.35),63,d,groundmat,2.6,G)
  ey=1.49 if y<0 else 3.16;block('Platform curb',(63,.19,.35),(0,ey,.175),mat('Curb','#aaa395'))
  chain_mesh('Clay safety edging',[((i*.83,ey+(-.15 if y<0 else .15),.358),(.75,.115,.008)) for i in range(-37,38)],mat('Safety ochre','#e1b855'))
 sta=gltf(S,'EP02 • Nieborowice station (CC BY)');rotate(sta,90);move_to(sta,(1,12.65,.35),8.20)
 rails()
 # Actual pine forest as shared GN instances. Leave silhouette gaps to show sky and facade.
 common_world.TREE=PINE;points=[(-7.6,6.9,0),(7.85,6.8,0),(10.95,8.2,0),(-9.65,5.9,0),(-15,9,0),(-13,13,0),(-11,22,0),(13,16,0),(15,13,0),(19,7,0),(22,0,0),(-22,-2,0),(11,23,0)]
 tr=common_world.tree_scatter(points);ng=tr.modifiers[0].node_group;inst=next(n for n in ng.nodes if n.type=='INSTANCE_ON_POINTS');ins=ng.nodes.new('FunctionNodeRandomValue');ins.data_type='FLOAT';ins.inputs[2].default_value=1.9;ins.inputs[3].default_value=3.75;ng.links.new(ins.outputs[1],inst.inputs['Scale'])
 # Mountain silhouettes in receding planes; rounded faceted ridges, not backdrop cards.
 random.seed(18)
 for i in range(16):
  x=-67+i*8.9;y=random.uniform(37,51);z=random.uniform(6,14)
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,-2));o=bpy.context.object;o.scale=(random.uniform(10,19),9,z);o.data.materials.append(mat('Distant mountain '+str(i%3),['#718c8d','#6b898c','#809594'][i%3]));relocate(o,collection('EP02 • Ridge'))
 brass=mat('Old brass','#dfad54',.30,.72);ink=mat('Enamel dark teal','#21494f');cream=mat('Enamel cream','#f6e7bf')
 for x in (-3.4,4.2):
  for dx in (-.58,.58):block('Bench iron leg',(.105,.43,.48),(x+dx,6.05,.62),ink)
  for j in range(4):block('Bench slat',(1.7,.11,.06),(x,5.83+j*.12,.93),mat('Varnished chestnut','#a1663c'),bev=.015)
  for j in range(3):block('Bench back slat',(1.7,.08,.09),(x,6.25,1.10+j*.115),mat('Varnished chestnut','#a1663c'),bev=.015)
 for px,py in [(-5.7,5.5),(5.83,5.72)]:
  earth=mat('Rich earth','#453b2a');fol=mat('Glossy summer leaves','#42823d');pine=mat('Deep leaf','#2e6942');pot=mat('Station brick planter','#ad6146')
  block('Original terracotta planter',(1.28,.6,.45),(px,py,.59),pot,bev=.045);block('Planter lip',(1.35,.65,.09),(px,py,.848),trim if 'trim' in locals() else mat('Sandstone','#cfb18c'),bev=.025);block('Live planting bed',(1.21,.52,.06),(px,py,.89),earth)
  for j in range(6):
   z=.98+random.uniform(0,.14);bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(px-.49+j*.185,py+random.uniform(-.08,.08),z));ob=bpy.context.object;ob.scale=(.205,.19,.21+random.uniform(0,.10));ob.data.materials.append(fol if j%2 else pine);relocate(ob,collection('EP02 • Foliage'))
 sx=1.40;sy=5.88
 for dx in (-1.40,1.40):block('Enamel sign posts',(.076,.076,1.70),(sx+dx,sy,1.19),ink)
 block('Station enamel board frame',(3.14,.11,.75),(sx,sy,2.02),brass,bev=.03)
 block('Station enamel board',(3.07,.026,.674),(sx,sy-.065,2.02),ink,bev=.012)
 flat('GA ĐÈO MÂY',(sx,sy-.082,2.13),.30,cream);flat('ĐỘ CAO 840 MÉT',(sx,sy-.082,1.86),.163,cream)
 cx=-2.05;cy=5.6;cz=2.90
 cyl('Platform clock post',.065,2.65,(cx,cy,1.67),ink);cyl('Clock housing',.48,.17,(cx,cy,cz),ink,(math.pi/2,0,0));cyl('Clock cream face',.427,.024,(cx,cy-.098,cz),cream,(math.pi/2,0,0))
 for k in range(12):
  a=k*math.pi/6;o=block('Hour mark',(.022,.013,.059),(cx+.353*math.sin(a),cy-.117,cz+.353*math.cos(a)),ink);o.rotation_euler.y=a
 for a,L,W in [(RAD(130),.205,.032),(RAD(120),.326,.019)]:
  o=block('Stopped at 4:20',(W,.017,L),(cx+L/2*math.sin(a),cy-.135,cz+L/2*math.cos(a)),ink);o.rotation_euler.y=a
 cyl('Clock arbor',.036,.016,(cx,cy-.15,cz),brass,(math.pi/2,0,0))
 return sta
def doorway():
 Y=-4.82;floor=.35
 teal=mat('Matte Prussian teal','#426c70');trim=mat('Warm ivory millwork','#ede1bd');mah=mat('Maroon lacquer','#9e4b3c',.42);mar=mat('Sunken wood panel','#873e35',.50);gold=mat('Spun brass','#e0b35f',.24,.73);nav=mat('Green painted wainscot','#365b5c')
 for x in (-2.81,2.81):
  block('Plaster wall',(4.2,.23,3.7),(x,Y,2.15),teal);block('Paneled dado',(4.2,.055,.88),(x,Y-.138,.79),nav)
  block('Dado top',(4.2,.084,.06),(x,Y-.16,1.245),trim);block('Skirting',(4.2,.086,.12),(x,Y-.16,.414),trim)
  for d in (-1.8,-1.2,-.6,0,.6,1.2,1.8):block('Dado stile',(.04,.026,.73),(x+d,Y-.181,.84),teal)
 block('Doorway lintel plaster',(1.45,.23,1.2),(0,Y,3.55),teal)
 for x in (-.722,.722):block('Ivory casing',(.13,.21,2.71),(x,Y-.10,1.70),trim,bev=.018)
 block('Ivory header',(1.58,.21,.14),(0,Y-.10,3.035),trim,bev=.018);block('Sill',(1.39,.3,.03),(0,Y,.36),gold)
 hinge=empty('Door hinge',(-.65,Y,0))
 leaf=block('Birthday door',(1.30,.093,2.55),(0,Y,1.65),mah,bev=.016);bpy.context.view_layer.update();parent(leaf,hinge)
 for x in (-.31,.31):
  for z,hh in [(1.03,.94),(2.12,.86)]:
   panel=block('Recessed door panel',(.48,.024,hh),(x,Y-.057,z),mar,bev=.027);bpy.context.view_layer.update();parent(panel,hinge)
   for dx in (-.25,.25):
    ob=block('Raised stile',(.022,.029,hh+.02),(x+dx,Y-.068,z),mah);bpy.context.view_layer.update();parent(ob,hinge)
   for dz in (-hh/2,hh/2):
    ob=block('Raised rail',(.51,.029,.023),(x,Y-.068,z+dz),mah);bpy.context.view_layer.update();parent(ob,hinge)
 for sign in (-1,1):
  p=block('Escutcheon',(.145,.035,.32),(.47,Y+sign*.067,1.47),gold,bev=.027);bpy.context.view_layer.update();parent(p,hinge)
  p=sphere('Magical brass knob',(.47,Y+sign*.15,1.48),(.113,.091,.113),gold);bpy.context.view_layer.update();parent(p,hinge)
  small=mat('Keyhole','#624324');p=block('Key slot',(.018,.012,.05),(.47,Y+sign*.088,1.37),small);bpy.context.view_layer.update();parent(p,hinge)
 for x in range(-9,10):
  for y in range(3):
   xx=x*.41;yy=Y-.30-y*2.05-(x%2)*.30
   block('Oak floorboard',(.406,2.045,.06),(xx,yy,.335),mat('Floor '+str((x+y)%4),['#ad835d','#a77c57','#b58b64','#ad8056'][(x+y)%4]),g=G)
 # Simple 2D home artwork; original silhouettes and type.
 for x,wz,t in [(-1.41,2.12,'↗'),(1.43,2.2,'10')]:
  block('Small cherry picture frame',(.51,.066,.6),(x,Y-.16,wz),mat('Cherry frame','#80523a'));block('Picture paper',(.46,.02,.55),(x,Y-.206,wz),trim)
  flat(t,(x,Y-.221,wz+.02),.26,mar)
 return hinge
def run():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=['check','stills','motion'],required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);a.out.mkdir(exist_ok=True,parents=True)
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;render_settings(s,True);s.render.use_overwrite=True;s.render.use_placeholder=False;sta=station();hinge=doorway();look('bright')
 sun=next(x for x in bpy.data.objects if x.type=='LIGHT' and x.data.type=='SUN');sun.rotation_euler=Vector((10,20,-28)).to_track_quat('-Z','Y').to_euler();sun.data.energy=4.45;sun.data.color=(1,.84,.68);s.view_settings.exposure=.25
 for o in sta:
  for mt in o.data.materials:
   if mt and mt.use_nodes:
    grade=mt.node_tree.nodes.get('Guide Look Saturation')
    if grade:grade.inputs['Value'].default_value=1.28;grade.inputs['Saturation'].default_value=1.16
 lamp('Bedroom window warm baffle',(-2.2,-7.2,3.8),(0,-4.8,1.3),250,(1,.83,.66),3.6)
 floor=ground(.85,-5.56,z_start=1.15,collection_name=G);boy=actor('MINH',(.85,-5.56,floor),'#c96837')
 for f,angle,x,y in [(1,75,.85,-5.56),(30,75,.85,-5.56),(44,80,.85,-5.50),(61,51,.97,-5.50),(84,18,1.07,-5.6),(143,11,1.10,-5.72)]:
  pose(boy,f,{'Head':(-4,(-4 if f<50 else -15),0),'Upperarm.R':(angle,0,0),'Upperarm.L':(3,0,-6),'Lowerarm.R':(4 if f<48 else 14,0,0)},(.85 if f<44 else x,y,floor))
 # 6 seconds from real narration clause, at 24fps: turn + reveal, not a fake camera pan.
 keys=[(1,0),(32,0),(48,8),(84,78),(119,102),(143,103)]
 for f,z in keys:hinge.rotation_euler.z=RAD(z);hinge.keyframe_insert('rotation_euler',frame=f)
 e0=(-.57,-7.11,1.90);v0=(.43,-4.93,1.52);e1=(-.52,-7.24,1.86);v1=(.25,-4.80,1.68);e2=(-.25,-7.53,1.82);v2=(.25,8.5,2.38)
 pan=camera('EP02_CAM_PORTAL',e0,v0,32);camera_path(pan,[(1,e0,v0),(50,e1,v1),(100,e2,v2),(143,(-.21,-7.65,1.74),(.50,8.4,2.83))])
 wide=camera('EP02_CAM_STATION',(-6.4,-1.30,2.41),(.3,10.1,2.75),31);clue=camera('EP02_CAM_840',(-.05,2.35,2.25),(1.08,5.9,2.05),31)
 cue=json.loads((BASE/'cue/preview-cue.json').read_text());nframes=cue['frames'];turn=cue['turn_frame']
 def convert(frame):
  # The syllable 'vặn' anchors the turn. Other spatial keys are preserved proportionally around it.
  return 1+(frame-1)*(turn-1)/31 if frame<=32 else turn+(frame-32)*(nframes-turn)/111
 for animated in [hinge,pan,boy]:
  for fcurve in animated.animation_data.action.fcurves:
   for keyframe in fcurve.keyframe_points:
    keyframe.co.x=convert(keyframe.co.x)
   fcurve.update()
 plan={'frames':nframes,'fps':24,'shots':[{'shot':'EP02_place_hook','frame_in':1,'camera':pan.name}]};mark_shots(s,plan);s.camera=pan;bpy.context.view_layer.update()
 lo,hi=bbox(sta);checks={'preset':'shared build_full.render_settings(draft=True)','world':'common.gltf/move_to + reference_world.pbr/surface + original episode dressing + world.tree_scatter + lighting.look(bright)','station_bbox':[list(lo),list(hi)],'floor':floor,'ground_collection':G,'voice_clause':1,'fps':24,'frames':nframes,'turn_frame':turn,'public_rig':'independent 13-FK with shared rigs.pose; no private raw meshes/faces','fk_curves':len(boy.animation_data.action.fcurves),'blender':bpy.app.version_string,'markers':[m.name for m in s.timeline_markers],'actual_start_mid_end':[]}
 for f in (1,(nframes+1)//2,nframes):
  s.frame_set(f);s.camera=pan
  proj=world_to_camera_view(s,pan,Vector((.47,-4.97,1.48)) if f==1 else Vector((0,-4.81,1.65)) if f!=nframes else Vector((1.4,5.88,2.02)))
  checks['actual_start_mid_end'].append({'f':f,'focus_xy':[round(proj.x,3),round(proj.y,3)],'focus_in_frame':0<proj.x<1 and 0<proj.y<1,'camera_xyz':list(pan.location),'hinge_angle':round(math.degrees(hinge.rotation_euler.z),1)})
 checks['station_LOS']=camera_clear(wide,Vector((1.4,5.79,2.02)))
 checks['clue_LOS']=camera_clear(clue,Vector((1.4,5.79,2.02)))
 assert all(q['focus_in_frame'] for q in checks['actual_start_mid_end']),checks
 assert len(boy.animation_data.action.fcurves)>=39 and checks['station_LOS'] and checks['clue_LOS'],checks
 (a.out/'audit.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));print('EPISODE_02_QA',json.dumps(checks,ensure_ascii=False))
 if a.mode=='check':return
 if a.mode=='stills':
  s.render.resolution_percentage=50
  s.timeline_markers.clear() # prevent bound-camera timeline from overriding scouting cameras during render
  for name,cam,f in [('01-knob',pan,1),('02-hinge',pan,(nframes+1)//2),('03-doorway',pan,nframes),('04-ga-deo-may',wide,nframes),('05-840m',clue,nframes)]:
   s.frame_set(f);s.camera=cam;s.render.filepath=str(a.out/(name+'.png'));bpy.ops.render.render(write_still=True)
 else:
  s.render.resolution_percentage=25;s.camera=pan;s.render.filepath=str(a.out/'f_');bpy.ops.render.render(animation=True)
if __name__=='__main__':run()
