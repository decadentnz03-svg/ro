"""Preflight-only SOURCE-specific WHOLEHOUSE standalone native asset collection library.
Large house/rooms/road authored from actual source; licensed downloaded box/pan/egg are genuine model meshes. No episode actor animation or source camera. Canonical T1 left unchanged/read-only.
"""
import bpy as b, math,hashlib,json
from pathlib import Path
from mathutils import Vector as V,Matrix
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent;P=R/'base/props';b.ops.wm.read_factory_settings(use_empty=True);S=b.context.scene;b.context.preferences.filepaths.save_version=0
H=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();assert H(R/'base/T1-original-input.blend')=='67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19'
def rgb(s):return tuple((int(s[i:i+2],16)/255)**2.2 for i in (0,2,4))
def material(n,c,rough=.80,emission=0,metal=0):
 m=b.data.materials.new(n);m.diffuse_color=(*rgb(c),1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if emission:p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=emission
 return m
def tex(n,c1,c2,scale=35,rough=.86,bump=.12,anis=None):
 m=material(n,c2,rough);nt=m.node_tree;N=nt.nodes;L=nt.links;tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=3;no.inputs['Roughness'].default_value=.65
 if anis:
  v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=anis;L.new(tc.outputs['Generated'],v.inputs[0]);L.new(v.outputs[0],no.inputs['Vector'])
 else:L.new(tc.outputs['Generated'],no.inputs['Vector'])
 ramp=N.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*rgb(c1),1);ramp.color_ramp.elements[1].position=.85;ramp.color_ramp.elements[1].color=(*rgb(c2),1);L.new(no.outputs['Fac'],ramp.inputs[0]);p=N.get('Principled BSDF');L.new(ramp.outputs[0],p.inputs['Base Color']);bu=N.new('ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.022;L.new(no.outputs['Fac'],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);return m
sage=tex('Hero pale green gray wall','a3b2a2','c9d3bf',40,.88,.085);timber=tex('Hero brown red timber','8f480f','a86a26',24,.81,.13,(1,2,7));darkwood=material('Dark slate wooden trim','423229',.80);foundation=material('Hero foundation slate','334f70',.87);inset=material('Dark masonry insets','172d4e',.9);cyan=material('Source cyan blue roof','00b8e5',.69);navy=material('Source door deep blue','273e59',.78);amber=material('Source warm yellow glass','ffdc25',.43,2.0);dim=material('WH source dim central window','b8c3af',.72);cream=tex('Living warm cream walls','f5dfc0','fae8ca',28,.90,.045);white=material('Interior source warm white','eeeae4',.80);wood=tex('WH warm wood source grain','a45b27','d99b54',12,.72,.18,(2,38,4));marble=tex('Kitchen gray marble counter','63717c','b8c0c6',9,.48,.15,(1,1.3,1));rug=tex('Turquoise rug','56b6cd','85d0df',50,.94,.16);bluefabric=tex('Sofa light blue fabric','476cab','7193ce',60,.92,.20);grass=tex('WH source lawn green detail','24562c','78b34e',150,.95,.21);road=tex('WH source gray asphalt physically textured','555d65','9c9ea1',110,.93,.24);con=tex('WH source light concrete footpath','a9b3b1','c9cfca',55,.90,.12);metal=material('WH road galvanized rail','809191',.55,0,.4)
# Strong source-based green variation and real shadows, no emission on walls/roof. Source warm yellow only in actual pane.
def collection(name):
 c=b.data.collections.new(name);S.collection.children.link(c);return c
def root(c,n,parent=None,loc=(0,0,0)):
 o=b.data.objects.new(n,None);c.objects.link(o);o.parent=parent;o.location=loc;return o
def mesh(c,n,verts,faces,mat,parent=None,loc=(0,0,0)):
 me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update();o=b.data.objects.new(n,me);c.objects.link(o);o.parent=parent;o.location=loc;me.materials.append(mat);return o
def box(c,n,loc,dim,mat,parent=None,bevel=0):
 v=[(x*dim[0]/2,y*dim[1]/2,z*dim[2]/2) for z in (-1,1) for y in (-1,1) for x in (-1,1)];f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)];o=mesh(c,n,v,f,mat,parent,loc)
 if bevel:
  mod=o.modifiers.new('Source modest native edge bevel','BEVEL');mod.width=bevel;mod.segments=2
 return o
def wall(c,n,x0,x1,y,z0,z1,openings,mat,parent,thick=.18):
 xs=sorted(set([x0,x1]+[q for a,b,_,_ in openings for q in (a,b)]));zs=sorted(set([z0,z1]+[q for _,_,a,b in openings for q in (a,b)]));
 for i,(a,b) in enumerate(zip(xs,xs[1:])):
  for j,(d,e) in enumerate(zip(zs,zs[1:])):
   if any(xa<(a+b)/2<xb and za<(d+e)/2<zb for xa,xb,za,zb in openings):continue
   box(c,f'{n}-{i}-{j}',((a+b)/2,y,(d+e)/2),(b-a,thick,e-d),mat,parent)
def window(c,n,x,y,z,w,h,parent,unlit=False):
 m=dim if unlit else amber
 for side in (-1,1):box(c,n+' vertical frame',(x+side*w/2,y,z),(.10,.18,h+.12),darkwood,parent);box(c,n+' horiz frame',(x,y,z+side*h/2),(w+.12,.18,.10),darkwood,parent)
 box(c,n+' amber pane',(x,y,z),(w-.12,.075,h-.12),m,parent)
 if not unlit:
  box(c,n+' center vertical',(x,y+.015,z),(.08,.20,h),darkwood,parent);box(c,n+' center horiz',(x,y+.015,z),(w,.20,.08),darkwood,parent)
def roof(c,parent):
 for side in (-1,1):
  for j in range(9):
   x=-5.44+j*1.21;xl=x;xh=x+1.25;y0=0;y1=side*4.0;z0=6.65;z1=4.0;v=[(xl,y0,z0),(xh,y0,z0),(xh,y1,z1),(xl,y1,z1),(xl,y0,z0-.20),(xh,y0,z0-.20),(xh,y1,z1-.20),(xl,y1,z1-.20)];f=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)];mesh(c,'main blue roof panel',v,f,cyan,parent)
 box(c,'main brown ridge',(0,0,6.75),(11.08,.18,.16),timber,parent,.025)
hero=collection('WHOLEHOUSE_HERO_PORTABLE_HOME');hr=root(hero,'WH portable house move root');box(hero,'Moving house foundation slab',(0,0,.35),(10.65,7.3,.70),foundation,hr,.025)
for sy in (-1,1):
 for j in range(14):
  x=-4.77+j*.73;box(hero,'Slate inset pattern',(x,sy*3.66,.22+.18*((j+int(sy>0))%2)),(.42,.045,.12),inset,hr)
wall(hero,'front real openings',-5.3,5.3,-3.55,.70,4,[(-4.67,-2.82,.70,2.40),(-1.45,-.16,1.92,3.18),(1.72,3.12,1.92,3.18)],sage,hr)
for x,z,w,hh,u in [(-.805,2.55,1.28,1.24,True),(2.42,2.55,1.40,1.26,False)]:window(hero,'front square opening',x,-3.69,z,w,hh,hr,u)
wall(hero,'rear wall',-5.3,5.3,3.55,.70,4,[(-4,-2.7,1.8,3.05),(-.65,.65,1.8,3.05),(2.7,4,1.8,3.05)],sage,hr)
for x in [-3.35,0,3.35]:window(hero,'rear pane',x,3.69,2.425,1.30,1.25,hr,x==0)
for x in (-5.2,5.2):box(hero,'Main side wall',(x,0,2.35),(.22,7.1,3.3),sage,hr)
for x in (-5.28,5.28):
 for y in (-3.61,3.61):box(hero,'Corner timber post',(x,y,2.02),(.42,.36,4.04),timber,hr,.018)
for y in (-3.66,3.66):box(hero,'Bottom timber trim',(0,y,.73),(10.8,.18,.18),timber,hr)
# Source rear distinct central timber strip, native existing façade detail per prior source R4G.
box(hero,'WH source rear brown trim beam',(1.10,3.66,1.99),(.42,.27,3.98),timber,hr)
for x in (-5.20,5.20):mesh(hero,'Closed main gable',[(x,-3.62,4),(x,3.62,4),(x,0,6.65)],[(0,1,2)],sage,hr)
roof(hero,hr)
entry=root(hero,'Hero entry appendage',hr,(-3.70,-4.38,0));wall(hero,'entry gable wall',-1.38,1.38,-1.05,.70,4.20,[(-.85,.85,.70,2.57),(-.62,.62,2.62,3.84)],sage,entry)
for x in (-1.37,1.37):
 box(hero,'Entry side wall',(x,-.04,2.40),(.22,2.0,3.45),sage,entry);box(hero,'Entry brown post',(x,-1.07,2.15),(.38,.28,4.25),timber,entry)
box(hero,'Entry foundation slab',(0,-.02,.35),(2.74,2.10,.70),foundation,entry,.02);box(hero,'Entry navy lower door panel',(0,-1.14,1.28),(1.67,.13,1.10),navy,entry,.01);box(hero,'Entry navy source threshold',(0,-1.14,.43),(1.67,.13,.83),navy,entry)
# Native actual round-shaped aperture with ring and separate real warm pane, crossbars; not flat picture.
rad=.61;z=3.23;verts=[];faces=[]
for side in (-1,1):
 for i in range(32):
  a=-math.pi/2+i*math.pi/32;aa=a+math.pi/32;v=[(side*rad*math.cos(a),-1.05,z+rad*math.sin(a)),(side*rad*math.cos(aa),-1.05,z+rad*math.sin(aa)),(side*.62,-1.05,z+rad*math.sin(aa)),(side*.62,-1.05,z+rad*math.sin(a))];mesh(hero,'True round wall aperture surround',v,[(0,1,2,3)],sage,entry)
for ring in (True,False):
 v=[];f=[];N=64;rr=rad if ring else .55
 for i in range(N):
  a=i*2*math.pi/N;v.append((rr*math.cos(a),-1.19,z+rr*math.sin(a)))
 if ring:
  for i in range(N):
   a=i*2*math.pi/N;v.append((.51*math.cos(a),-1.195,z+.51*math.sin(a)))
  for i in range(N):j=(i+1)%N;f.append((i,j,N+j,N+i))
 else:f=[tuple(range(N))]
 mesh(hero,'Entry round golden quartered window '+('ring' if ring else 'glass'),v,f,darkwood if ring else amber,entry)
box(hero,'Entry round golden quartered window crossbar H',(0,-1.20,3.23),(1.12,.16,.105),darkwood,entry);box(hero,'Entry round golden quartered window crossbar V',(0,-1.20,3.23),(.10,.16,1.12),darkwood,entry)
for side in (-1,1):
 o=box(hero,'Entry cyan gable slab',(side*.79,-.08,4.27),(math.hypot(1.55,1.05)+.18,2.60,.20),cyan,entry,.025);o.rotation_euler.y=side*math.atan2(1.05,1.55)
mesh(hero,'Entry gable closure',[(-1.55,-1.08,3.71),(1.55,-1.08,3.71),(0,-1.08,4.76)],[(0,1,2)],sage,entry);box(hero,'House interior floor slab',(0,0,.74),(10.2,6.85,.12),wood,hr)
# Native self-authored rooms (source straightforward basic furniture). Integrate actual copies into same carried house.
L=collection('WHOLEHOUSE_LIVINGROOM');lr=root(L,'Living room asset root');box(L,'Wood floor',(0,0,-.08),(6.4,4.8,.16),wood,lr);box(L,'Cream back wall',(0,2.32,1.52),(6.4,.14,3.04),cream,lr);box(L,'White baseboard',(0,2.22,.10),(6.4,.06,.20),white,lr);box(L,'Blue rug',(0,-.88,.015),(3.75,2.36,.025),rug,lr)
box(L,'Sofa plinth',(0,1.55,.27),(3.08,1,.46),bluefabric,lr,.07)
for x in (-.68,.68):box(L,'Sofa seat',(x,1.38,.59),(1.30,.93,.22),bluefabric,lr,.06);box(L,'Sofa back cushion',(x,1.94,1.03),(1.30,.27,.87),bluefabric,lr,.07)
for x in (-1.42,1.42):box(L,'Sofa armrest',(x,1.56,.76),(.31,.97,.65),bluefabric,lr,.07)
for x in (-1.23,1.23):
 for y in (1.15,1.99):box(L,'Sofa feet',(x,y,.08),(.12,.12,.15),inset,lr,.01)
box(L,'Wood coffee table top',(-.5,-.77,.55),(1.95,1.08,.15),wood,lr,.02)
for x in(-1.23,.23):
 for y in(-1.16,-.38):box(L,'Coffee table leg',(x,y,.275),(.11,.11,.52),wood,lr,.015)
box(L,'Blue rectangle table item',(-.73,-.72,.637),(.35,.25,.025),rug,lr,.004)
K=collection('WHOLEHOUSE_KITCHEN');kr=root(K,'Kitchen asset root');box(K,'Kitchen cream tile',(0,0,-.08),(5.5,4.9,.16),white,kr)
for x in range(-4,5):box(K,'Floor tile grout X',(x*.60,0,.003),(.012,4.9,.008),marble,kr)
for y in range(-4,5):box(K,'Floor tile grout Y',(0,y*.60,.004),(5.5,.012,.008),marble,kr)
box(K,'Kitchen seafoam wall',(-2.65,0,1.51),(.13,4.9,3.02),sage,kr);box(K,'Kitchen cyan and aqua back wall',(0,2.39,1.51),(5.5,.13,3.02),material('Kitchen blue green wall','96cbd2'),kr);box(K,'Island cabinet',(0,-.15,.52),(2.7,1.15,1.02),material('Island teal blue','3094b6'),kr,.012);box(K,'Island stone slab',(0,-.15,1.06),(2.94,1.34,.12),marble,kr,.018);box(K,'Induction cooktop',(0,-.12,1.13),(1.46,.73,.035),inset,kr,.008)
for c,a,ww,dd,m in [(L,lr,6.4,4.8,cream),(K,kr,5.5,4.9,sage)]:
 wall(c,'Complete interior front with door',-ww/2,ww/2,-dd/2,.02,3.04,[(-.62,.52,.02,2.18)],m,a);box(c,'Complete interior right wall',(ww/2-.06,0,1.52),(.12,dd,3.04),m,a)
 if c==L:box(c,'Complete interior left wall',(-ww/2+.06,0,1.52),(.12,dd,3.04),m,a)
 box(c,'Complete interior ceiling',(0,0,3.07),(ww,dd,.14),white,a)
for c,a,place in [(L,lr,(-2.62,-1.62,.83)),(K,kr,(2.45,-1.62,.83))]:
 rr=root(hero,'Integrated '+a.name,hr,place);rr.scale=(.76 if c==L else .74,.74,.75)
 for ob in list(c.objects):
  if ob.type=='EMPTY' or ob.parent!=a or ob.name.startswith('Complete interior front'):continue
  no=ob.copy();hero.objects.link(no);no.name='Interior integrated '+ob.name;no.parent=rr;no.location=ob.location
# Source structural road and guardrail asset, no downloaded environment. Actual source scene placement later only under dual auth.
roadc=collection('WHOLEHOUSE_SOURCE_ROAD_COMPONENTS');rr=root(roadc,'Source road components root');box(roadc,'Source asphalt road segment',(0,0,-.025),(18,7.3,.052),road,rr);box(roadc,'Source pale sidewalk',(0,-4.15,.008),(18,1.15,.12),con,rr)
for y in(-.10,.10):box(roadc,'Source yellow road line',(0,y,.008),(18,.095,.012),material('Source yellow road mark','eec62a'),rr)
box(roadc,'Source galvanized road guardrail',(0,-3.9,.62),(17,.10,.13),metal,rr)
for x in range(-8,9,2):box(roadc,'Source guardrail post',(x,-3.9,.36),(.12,.12,.66),metal,rr)
# Source hearts known independently floating VFX, separate from face/body.
VFX=collection('WHOLEHOUSE_SOURCE_HEART_VFX');pts=[]
for i in range(64):
 a=i*2*math.pi/64;pts.append((16*math.sin(a)**3/32,0,(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/32))
mesh(VFX,'Graphic pink heart',pts,[tuple(range(64))],material('Source magenta heart','d91d68',.72,.08))
# Actual licensed downloaded GLTF/GLB source props physics; no arbitrary substitute.
def imported_asset(name,path):
 c=collection('WHOLEHOUSE_PROP_'+name);r=root(c,name+' asset root');before=set(b.data.objects);b.ops.import_scene.gltf(filepath=str(path));objs=[o for o in b.data.objects if o not in before];
 for ob in objs:
  mw=ob.matrix_world.copy()
  for cc in list(ob.users_collection):cc.objects.unlink(ob)
  c.objects.link(ob)
  if ob.parent is None or ob.parent not in objs:ob.parent=r;ob.matrix_world=mw
 b.context.view_layer.update();return c,r,objs
boxc,br,bo=imported_asset('MovingBox',P/'polyhaven-box/cardboard_box_01_1k.gltf');bm=next(o for o in bo if o.type=='MESH');panel,pan,po=imported_asset('FryingPan',P/'pan.glb');eggc,egg,eo=imported_asset('FriedEgg',P/'egg.glb')
# Source-specific black handling marks in 2D, conformed via ACTUAL box mesh raycast (source user explicitly wanted black print legible). CC0 base mesh and original model materials untouched.
mark=b.data.materials.new('WH source near-black carton handling graphic');mark.use_nodes=True;nt=mark.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.004,.004,.003,1);bs.inputs['Roughness'].default_value=.93;im=nt.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(O/'freight-symbols-actual-source-style.png'));im.image.pack();im.image.use_fake_user=True;nt.links.new(im.outputs['Alpha'],bs.inputs['Alpha'])
pts=[bm.matrix_world@v.co for v in bm.data.vertices];lo=V([min(v[i] for v in pts) for i in range(3)]);hi=V([max(v[i] for v in pts) for i in range(3)]);mw=bm.matrix_world;iv=mw.inverted();vv=[];ff=[];uv=[];hits=0
for j in range(9):
 for i in range(9):
  u=i/8;v=j/8;x=lo.x+(hi.x-lo.x)*(.61+.32*u);z=lo.z+(hi.z-lo.z)*(.12+.48*v);ok,hit,no,fi=bm.ray_cast(iv@V((x,lo.y-.04,z)),(iv.to_3x3()@V((0,1,0))).normalized());hits+=int(ok);assert ok,('actual carton front ray no hit',i,j);q=mw@hit;q.y-=.0025;vv.append(q);uv.append((u,v))
for j in range(8):
 for i in range(8):k=j*9+i;ff.append((k,k+1,k+10,k+9))
dec=mesh(boxc,'WH actual source freight handling print',vv,ff,mark,br);u=dec.data.uv_layers.new();
for li in dec.data.loops:u.data[li.index].uv=uv[li.vertex_index]
# Native 2D label note source front physical geometry, all 81 ray hits actual.
# Preflight native material source grass/concrete test plane, independent original T1 untouched.
pre=collection('WHOLEHOUSE_PREVIEW_SURFACE_MATERIALS');pgr=box(pre,'WHOLEHOUSE source lawn comparison plane',(0,0,-.035),(12,9,.05),grass);pc=box(pre,'WHOLEHOUSE source path comparison',(0,-4.50,-.008),(12,1.5,.07),con)
# Each asset remains separate; local root origins unchanged. Collections initially linked but actual preflight render hides unrelated ones as needed, not T1.
for im in b.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=8;S.render.threads=2;S.render.resolution_x=640;S.render.resolution_y=640;S.world=b.data.worlds.new('Standalone asset neutral source world');S.world.use_nodes=True;bg=S.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.37,.52,.66,1);bg.inputs[1].default_value=.8
out=O/'native/WHOLEHOUSE-recovery-source-asset-library.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);inv={}
for c in list(S.collection.children):inv[c.name]=[{'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'vertices':len(o.data.vertices) if o.type=='MESH' else None,'materials':[s.material.name for s in o.material_slots if s.material]} for o in c.objects]
proof={'source_sha256':__import__('os').environ['AUTHORIZED_SOURCE_SHA256'],'actual_native_asset_library_sha256':H(out),'actual_original_T1_immutable_sha256':H(R/'base/T1-original-input.blend'),'source_actual_licensed_asset_manifest_sha256':H(R/'handoff/source-analysis/recovered-licensed-small-prop-assets.json'),'actual_inventories':inv,'actual_carton_ray_hits':hits,'actual_prop_native_geometry_counts':{'box':sum(len(o.data.vertices) for o in bo if o.type=='MESH'),'pan':sum(len(o.data.vertices) for o in po if o.type=='MESH'),'egg':sum(len(o.data.vertices) for o in eo if o.type=='MESH')},'source_component_preflight_only_no_episode_animation_camera':True};(O/'native/actual-recovered-source-asset-native-inventory.json').write_text(json.dumps(proof,indent=2));print('ACTUAL STANDALONE source asset preflight saved',H(out),'hero',len(hero.objects),'cardboard decal real ray hits',hits,flush=True)
