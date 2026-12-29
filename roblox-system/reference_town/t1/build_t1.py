"""Add original T1 housing to the pinned T0 B .blend. No landscape edits or source video assets."""
import argparse,sys,os,json,hashlib,math,collections,struct,random,time
from pathlib import Path
from mathutils import Vector,Matrix
import bpy
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--variant',default='A');p.add_argument('--preflight',action='store_true');p.add_argument('--full',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
root=a.root.resolve();base=a.base.resolve();out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'roblox-system/06_qa/cinematic'))
from gate import digest,Report,sha,write
from prop_capture import PropAudit
from prop_policy import verify_prop_evidence
from world_gate import check_world_plan,context_summary
from capture import environment_snapshot,world_layout,collision_report,rounded
assert sha(base/'T0-infrastructure.blend')=='1743541623146d1713cdcd35336b5a746602efc53d242a269d3a798050c58408'
assert json.loads((base/'world-gate.json').read_text())['pass']
m=json.loads((base/'world-plan.json').read_text());assert json.loads((base/'render-finish.json').read_text())['source_commit']=='2c09123c8acdbcf2e05a1e6c24b490e3d8783c4d'
bpy.ops.wm.open_mainfile(filepath=str(base/'T0-infrastructure.blend'),load_ui=False)
scene=bpy.context.scene
mesh_digest={}
def unchanged_signature():
 h=hashlib.sha256()
 for o in sorted(bpy.data.objects,key=lambda o:o.name):
  if o.name.startswith('T1 '):continue
  if o.type!='MESH':continue
  k=o.data.name
  if k not in mesh_digest:
   d=o.data;z=hashlib.sha256();z.update(str((len(d.vertices),len(d.polygons))).encode())
   for v in d.vertices:z.update(struct.pack('<3f',*v.co))
   for x in d.polygons:z.update(struct.pack('<I',x.material_index));z.update(struct.pack('<'+'I'*len(x.vertices),*x.vertices))
   z.update(repr([q.name for q in d.materials]).encode());mesh_digest[k]=z.hexdigest()
  h.update(repr((o.name,k,mesh_digest[k],[[round(v,7) for v in row] for row in o.matrix_world],o.hide_render)).encode())
 return h.hexdigest()
baseline_count=sum(o.type=='MESH' for o in bpy.data.objects);baseline_sig=unchanged_signature()
col=bpy.data.collections.new('T1 detached architecture');scene.collection.children.link(col)
def srgb(s):
 s=s.lstrip('#');xs=[int(s[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in xs)
def mat(n,hex,r=.87,em=None):
 m=bpy.data.materials.new('T1 '+n);c=srgb(hex);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=r
 if em:bs.inputs['Emission Color'].default_value=(*em[0],1);bs.inputs['Emission Strength'].default_value=em[1]
 return m
palette={}
for k,vals in {
 'cyan':('#BACDB7','#B34B19','#29E1ED','#0A80BE','#354B66'),
 'red':('#F1E9D0','#70391B','#E12C39','#941C30','#384A52'),
 'green':('#329E38','#FAF5E9','#213E4D','#183044','#334755'),
 'brick':('#AB2C45','#FAF4E8','#26384D','#172C41','#394B5B'),
 'ochre':('#D7BE88','#7B5032','#427F8D','#275365','#344552'),
 'civic':('#9D2546','#EEECE0','#283B38','#182D2B','#3B4655')}.items():palette[k]=[mat(k+' '+str(i),v) for i,v in enumerate(vals)]
foundation=mat('slate masonry','#34445E');masonry=mat('dark slate inset','#202C3D');brickDark=mat('burgundy masonry','#682234');greenDark=mat('green inset','#286C37')
floorM=mat('natural timber floor','#946641');inner=mat('warm interior paint','#C1C5AA');doorM=mat('timber joinery','#704324');frameDark=mat('dark window frame','#493722');frameEdge=mat('slate surround','#293B51');white=mat('chalk white trim','#F3F0DA')
glassM=[mat('warm pane '+str(i),'#B68E16',.54,em=((.93,.83,.009),q)) for i,q in enumerate((1.00,1.12,1.20))]
concrete=bpy.data.materials.get('T0 clean warm concrete');assert concrete
inventory=m['prop_provenance']['objects'];place=m['places'][0];env=place['environment'];layout=place['layout'];lighting_bindings=m['world_look']['lighting']
before_names=set(o.name for o in bpy.data.objects)
placements=json.loads((root/'roblox-system/reference_town/t1/placement.json').read_text())
trees=json.loads((base/'layout-audit.json').read_text())['trees'];house_rows=[];new_lights=[];new_glass=[];layout_ids=[]
# Batched physical solids: categories become actual independently named meshes, not mere decals or flat sprites.
class House:
 def __init__(self,q):
  self.q=q;self.id='T1 '+q['id'];self.w=q['width'];self.d=q['depth'];self.n=q['stories'];self.key=q['variant'];self.c=q['x'],q['y'];self.angle=0 if q['front_sign']==1 else math.pi
  if q.get('axis')=='x':self.angle=-q['front_sign']*math.pi/2
  self.matrix=Matrix.Translation(Vector((*self.c,0)))@Matrix.Rotation(self.angle,4,'Z');self.data={};self.window_count=0;self.wall,self.trim,self.roof,self.roofedge,self.plinth=palette[self.key];self.top=.35;self.h=3.15 if self.n==3 else 2.85
  self.total=self.top+self.h*self.n;self.stair_y=-self.d/2+.75;self.stair_x=-self.w/2+.55
  self.grounds=[]
 def v(self,x,y,z):return tuple(self.matrix@Vector((x,y,z)))
 def poly(self,sem,vs,fs,ma):
  v,f,mats,mi=self.data.setdefault(sem,([],[],[],[]));k=len(v);v.extend(vs);f.extend(tuple(k+i for i in u) for u in fs)
  if ma not in mats:mats.append(ma)
  mi.extend([mats.index(ma)]*len(fs))
 def box(self,sem,x0,x1,y0,y1,z0,z1,ma):
  if min(x1-x0,y1-y0,z1-z0)<.00001:return
  vs=[(x,y,z) for z in (z0,z1) for y in(y0,y1) for x in (x0,x1)]
  self.poly(sem,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],ma)
 def prism(self,sem,base,vec,ma):
  n=len(base);vs=base+[tuple(Vector(v)+Vector(vec)) for v in base];fs=[tuple(reversed(range(n))),tuple(n+i for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];self.poly(sem,vs,fs,ma)
 # plane coordinates: front/back use horizontal x, side walls along horizontal y
 def span(self,axis,c,u0,u1,z0,z1,t,ma,sem='wall_shell'):
  if axis=='y':self.box(sem,u0,u1,c-t/2,c+t/2,z0,z1,ma)
  else:self.box(sem,c-t/2,c+t/2,u0,u1,z0,z1,ma)
 def panelwall(self,axis,c,lo,hi,bot,top,holes,thick,ma):
  us=sorted(set([lo,hi]+[v for x in holes for v in x[:2]]));zs=sorted(set([bot,top]+[v for x in holes for v in x[2:4]]))
  assert all(lo-.0001<=v<=hi+.0001 for v in us) and all(bot-.0001<=v<=top+.0001 for v in zs)
  for u0,u1 in zip(us,us[1:]):
   for z0,z1 in zip(zs,zs[1:]):
    u=(u0+u1)/2;z=(z0+z1)/2
    if any(a0<u<b0 and c0<z<d0 for a0,b0,c0,d0,*_ in holes):continue
    self.span(axis,c,u0,u1,z0,z1,thick,ma)
 def frame(self,axis,c,u,z,w,h,sgn,door=False):
  ma=self.trim if self.key in ('green','brick','civic') else frameDark
  # physical paint surrounds and recessed internal 4 panes within the actual cutout
  outer=c+sgn*.12;edge=.095
  for U in (u-w/2-.035,u+w/2-.035):self.span(axis,outer,U,U+.07,z-.035,z+h+.035,.105,ma,'opening_frame')
  for Z in (z-.035,z+h-.035):self.span(axis,outer,u-w/2,u+w/2,Z,Z+.07,.105,ma,'opening_frame')
  if door:
   # openable joinery leaf left ajar; leave true doorway and entry clear
   if axis=='y':
    H=u-w/2+.075;Y=c+.075;ang=math.radians(76);pts=[(H,Y),(H+(w-.15)*math.cos(ang),Y+(w-.15)*math.sin(ang))]
    A,B=pts;dx=(B[0]-A[0]);dy=(B[1]-A[1]);ln=math.hypot(dx,dy);nx=-dy*.045/ln;ny=dx*.045/ln
    vs=[(A[0]+nx,A[1]+ny,z+.02),(B[0]+nx,B[1]+ny,z+.02),(B[0]-nx,B[1]-ny,z+.02),(A[0]-nx,A[1]-ny,z+.02)]
    self.prism('opening_frame',vs,(0,0,h-.08),doorM)
   return
  if self.key in ('cyan','red','ochre'):
   for U in (u-w/2-.07,u+w/2+.025):self.span(axis,c+sgn*.108,U,U+.045,z-.065,z+h+.065,.04,frameEdge,'opening_frame')
   for Z in (z-.07,z+h+.025):self.span(axis,c+sgn*.108,u-w/2-.07,u+w/2+.07,Z,Z+.045,.04,frameEdge,'opening_frame')
  f=.085;M=.055
  self.span(axis,c,u-M/2,u+M/2,z+.045,z+h-.045,.12,ma,'opening_frame')
  self.span(axis,c,u-w/2+.045,u+w/2-.045,z+h/2-M/2,z+h/2+M/2,.12,ma,'opening_frame')
  for a0,b0 in [(u-w/2+.055,u-M/2),(u+M/2,u+w/2-.055)]:
   for z0,z1 in [(z+.05,z+h/2-M/2),(z+h/2+M/2,z+h-.05)]:
    self.span(axis,c-sgn*.025,a0,b0,z0,z1,.055,glassM[(int(self.q['id'][1:])+self.window_count)%3],'glazing_surface')
  self.span(axis,c+sgn*.16,u-w/2-.10,u+w/2+.10,z-.11,z-.045,.22,self.trim,'opening_frame')
  self.window_count+=1
 def walls(self):
  w,d=self.w,self.d
  for level in range(self.n):
   z=self.top+self.h*level;top=z+self.h
   for axis,c,lo,hi,sgn in [('y',-d/2,-w/2,w/2,-1),('y',d/2,-w/2,w/2,1),('x',-w/2,-d/2+.13,d/2-.13,-1),('x',w/2,-d/2+.13,d/2-.13,1)]:
    holes=[];front=axis=='y' and sgn==-1
    winw=1.36 if self.n==3 else (1.18 if self.key in ('cyan','red','ochre') else 1.34);winh=1.13 if self.n!=3 else 1.42
    if front and level==0:
     doorw=1.35 if self.n==3 else 1.08
     holes.append((-doorw/2,doorw/2,z,z+2.18,True))
     centers=[lo*.60,hi*.60]
    elif self.n==3:
     centers=[lo*.68,lo*.22,hi*.22,hi*.68]
    elif front:
     centers=[lo*.48,hi*.48] if self.key in ('brick','green') else [0]
    elif axis=='y':
     centers=[lo*.52,hi*.52]
    else: centers=[lo*.54,hi*.53]
    for u in centers:
     bottom=z+.91
     if self.key=='civic' and level>0:bottom=z+.77
     holes.append((u-winw/2,u+winw/2,bottom,bottom+winh,False))
    self.panelwall(axis,c,lo,hi,z,top,holes,.22,self.wall)
    for u0,u1,z0,z1,isdoor in holes:self.frame(axis,c,(u0+u1)/2,z0,u1-u0,z1-z0,sgn,isdoor)
    # narrow foundation/eave story belts physically wrap into corner posts.
    if level>0:self.span(axis,c+sgn*.13,lo,hi,z-.11,z+.13,.16,self.trim,'structural_column')
    # Reference-style lower structural belt, not surface emission. Cyan has thicker warm framing.
    if level==0 and self.key in ('cyan','red','ochre'):
     self.span(axis,c+sgn*.13,lo,hi,z,z+.13,.16,self.trim,'structural_column')
    if self.key=='red' and front:
     # Timber framing on full-height wall strips outside the cutout glass and door.
     for u in (-self.w*.18,self.w*.18):
      if not any(a-.13<u<b+.13 for a,b,*_ in holes):
       self.span(axis,c+sgn*.13,u-.09,u+.09,z+.14,top-.13,.16,self.trim,'structural_column')
    if self.key in ('brick','green') and front:
     # sparse masonry-colored architectural face relief, never a full texture sticker.
     block=brickDark if self.key=='brick' else greenDark
     for k in range(6):
      u=lo+.64+(hi-lo-1.28)*(k%3)/2;zz=z+.40+(k//3)*1.92
      if any(a-.22<u<b+.22 and c0-.15<zz<d0+.15 for a,b,c0,d0,*_ in holes):continue
      self.span(axis,c+sgn*.112,u-.17,u+.17,zz,zz+.14,.013,block,'wall_shell')
  for sx in (-1,1):
   for sy in (-1,1):
    r=.17 if self.key in ('cyan','red') else .13
    self.box('structural_column',sx*w/2-r,sx*w/2+r,sy*d/2-r,sy*d/2+r,.29,self.total+.03,self.trim)
  # lower footing with slate block bond only in sparse bands. Basement is not a placeholder.
  self.box('foundation',-w/2-.09,w/2+.09,-d/2-.09,d/2+.09,-.18,.35,foundation)
  for i in range(int(w/.62)):
   u=-w/2+.34+i*.62
   if abs(u)<.83:continue
   self.span('y',-d/2-.095,u-.19,u+.19,.055,.20,.017,masonry,'foundation')
  # upper levels have an actual stairwell void (L/open-room layout, not solid blocks).
  for level in range(1,self.n):
   z=self.top+level*self.h
   x0,x1=self.stair_x,self.stair_x+1.12;y0,y1=self.stair_y,self.stair_y+4.65
   for n0,n1,k0,k1 in [(-w/2+.12,x0,-d/2+.12,d/2-.12),(x1,w/2-.12,-d/2+.12,d/2-.12),(x0,x1,-d/2+.12,y0),(x0,x1,y1,d/2-.12)]:
    self.box('floor_slab',n0,n1,k0,k1,z-.16,z,floorM)
   start=self.top+(level-1)*self.h
   ns=18;run=4.50;step=run/ns
   for i in range(ns):
    j=i if level%2 else ns-i-1;ya=self.stair_y+j*step
    self.box('stair_structure',x0+.04,x1-.04,ya,ya+step,start,start+self.h*(i+1)/ns,floorM)
  # Ceiling and partition at rear; full door opening connects front living and back room.
  self.box('floor_slab',-w/2+.10,w/2-.10,-d/2+.10,d/2-.10,self.total-.14,self.total,inner)
  for level in range(self.n):
   z=self.top+level*self.h;yy=d*.23
   xa=self.stair_x+1.3 if self.n>1 else -w/2+.13
   self.panelwall('y',yy,xa,w/2-.12,z,z+self.h-.14,[(-.48,.48,z,z+2.13,True)],.13,inner)
  self.box('floor_slab',-w/2+.13,w/2-.13,-d/2+.13,d/2-.13,.28,.35,floorM)
 def buildroof(self):
  w,d=self.w,self.d;top=self.total;family=self.key
  rise={'cyan':2.27,'red':2.50,'green':1.55,'brick':1.75,'ochre':1.68,'civic':2.65}[family]
  hip=family in ('green','brick') and int(self.q['id'][1:])%2==0
  x=w/2+(.59 if family=='cyan' else .46);y=d/2+(.52 if family=='cyan' else .43)
  if hip:
   # hip roof variation: two sloping long faces + two triangle ends; physical roof thickness
   r=d*.26;pk=top+rise
   faces=[[(-x,-y,top),(x,-y,top),(0,-r,pk)],[(-x,y,top),(0,r,pk),(x,y,top)],[(-x,-y,top),(0,-r,pk),(0,r,pk),(-x,y,top)],[(x,-y,top),(x,y,top),(0,r,pk),(0,-r,pk)]]
   for f in faces:self.prism('roof_shell',f,(0,0,.15),self.roof)
  else:
   for sy in (-1,1):
    self.prism('wall_shell',[(-w/2,sy*d/2-.075,top),(w/2,sy*d/2-.075,top),(0,sy*d/2-.075,top+rise)],(0,.15,0),self.wall)
    if family in ('red','cyan'):
     # Recessed structural fascia follows the gable edges with real thickness.
     timber=self.trim if family=='red' else self.roofedge
     self.span('y',sy*d/2+sy*.13,-w/2,w/2,top-.12,top+.04,.16,self.trim,'structural_column')
     if family=='red':
      self.span('y',sy*d/2+sy*.12,-.12,.12,top,top+rise-.06,.15,self.trim,'structural_column')
     for side in (-1,1):
      v0=Vector((side*w/2,sy*d/2+sy*.18,top+.025));v1=Vector((0,sy*d/2+sy*.18,top+rise-.025));dir=(v1-v0).normalized();off=Vector((-dir.z,0,dir.x))*.095
      self.prism('structural_column',[tuple(v0+off),tuple(v1+off),tuple(v1-off),tuple(v0-off)],(0,-sy*.13,0),timber)
   for side in (-1,1):
    def z(x0):return top+rise-rise*abs(x0)/x
    self.prism('roof_shell',[(0,-y,z(0)-.14),(side*x,-y,z(x)-.14),(side*x,y,z(x)-.14),(0,y,z(0)-.14)],(0,0,.14),self.roofedge)
    segments=9 if family=='cyan' else (5 if family=='red' else 1)
    for i in range(segments):
     gap=.038 if family=='cyan' else .018
     y0=-y+2*y*i/segments+gap;y1=-y+2*y*(i+1)/segments-gap
     panel_top=(.19+(i%3)*.024) if family=='cyan' else .12
     self.prism('roof_shell',[(0,y0,z(0)),(side*x,y0,z(x)),(side*x,y1,z(x)),(0,y1,z(0))],(0,0,panel_top),self.roof)
     if family=='cyan':
      # Thick separate panel lips at the eave, matching real seams and edge color.
      self.prism('roof_shell',[(side*(x-.10),y0,z(x)),(side*x,y0,z(x)-.045),(side*x,y1,z(x)-.045),(side*(x-.10),y1,z(x))],(0,0,panel_top*.56),self.roofedge)
   self.box('roof_shell',-.09,.09,-y-.02,y+.02,top+rise+.09,top+rise+.20,self.roofedge)
  if family=='red':
   # small gabled porch cover, timber structure and cream fill, chimney penetrates roof.
   sy=-d/2
   for k in (-1,1):
    self.box('structural_column',k*1.02-.07,k*1.02+.07,sy-.94,sy-.79,.35,2.59,self.trim)
    self.prism('roof_shell',[(0,sy-1.05,2.96),(k*1.23,sy-1.05,2.60),(k*1.23,sy+.10,2.60),(0,sy+.10,2.96)],(0,0,.14),self.roof)
   self.box('wall_shell',w*.25,w*.25+.56,d*.13,d*.13+.58,top+.32,top+rise+.19,self.plinth)
   self.box('roof_shell',w*.25-.07,w*.25+.63,d*.13-.07,d*.13+.65,top+rise+.19,top+rise+.32,self.plinth)
  if family=='civic':
   sy=-d/2
   for k in (-1,1):
    self.box('structural_column',k*1.55-.13,k*1.55+.13,sy-1.70,sy-1.42,.34,3.1,self.trim)
   self.box('roof_shell',-1.85,1.85,sy-1.9,sy+.08,3.05,3.29,self.trim)
  self.ridge=top+rise+.20
 def entrance(self):
  # T0 driveway stays intact. Add a short pedestrian approach from actual access endpoint to threshold.
  ax,ay=self.q['access_x'],self.q['access_y'];loc=self.matrix.inverted()@Vector((ax,ay,.20));front=-self.d/2
  # door threshold and outside landing, 2cm penetration at front to ensure no gap.
  reach=max(.85,abs(front-loc.y)+.10)
  a2=Vector((loc.x,loc.y,0));b=Vector((0,front-.05,0));dif=b-a2
  if dif.length>.03:
   perp=Vector((-dif.y,dif.x,0)).normalized()*.69
   vs=[tuple(q+Vector((0,0,.225))) for q in [a2+perp,a2-perp,b-perp,b+perp]]
   self.prism('path_surface',vs,(0,0,-.09),concrete)
  self.box('stair_structure',-.79,.79,front-.64,front+.012,.19,.35,concrete)
 def finish(self):
  self.walls();self.buildroof();self.entrance()
  for sem,(v,fs,ms,mi) in self.data.items():
   mesh=bpy.data.meshes.new(self.id+' '+sem+' mesh');mesh.from_pydata(v,[],fs);mesh.update()
   for ma in ms:mesh.materials.append(ma)
   for po,idx in zip(mesh.polygons,mi):po.material_index=idx
   o=bpy.data.objects.new(self.id+' '+sem,mesh);col.objects.link(o);o.matrix_world=self.matrix
   cl='path' if sem=='path_surface' else 'structure';inventory.append(dict(object=o.name,semantic=sem,physical_item=self.id+' building',purpose='original connected architectural structure',**{'class':cl}))
   if sem in ('wall_shell','roof_shell') or sem=='path_surface':
    role='path' if cl=='path' else 'building';o['asset_key']=self.id+'-'+sem;layout.append(dict(object=o.name,asset_key=o['asset_key'],role=role,source_url='authored T1 architecture',author='T1 original project',license='project authored'))
    if sem=='wall_shell':layout_ids.append(o.name)
   if sem=='glazing_surface':
    new_glass.append(o);lighting_bindings.append(dict(object=o.name,kind='window_glow',active_ranges=[[1,2]],why='Warm four-pane architectural glazing with genuine connected emission by day and dusk.'))
  for k in range(self.n):
   for j,dy in enumerate((-self.d*.27,self.d*.27)):
    l=bpy.data.lights.new(self.id+' interior practical '+str(k)+' '+str(j),'POINT');l.color=(1,.73,.27);l.energy=22;l.shadow_soft_size=.48
    o=bpy.data.objects.new(l.name,l);col.objects.link(o);o.location=self.v(0,dy,self.top+k*self.h+self.h*.82);new_lights.append(o)
  house_rows.append(dict(**self.q,window_openings=self.window_count,ridge_height=self.ridge,interior_levels=self.n,physical_window_4_panes=True,real_door_opening=True,actual_stairwell=self.n>1))
for q in placements:
 h=House(q);h.finish()
bpy.context.view_layer.update()
# Retain exact T0 mesh vertices/material slots/transforms/names and no deleted objects.
assert before_names<=set(o.name for o in bpy.data.objects);mesh_digest.clear();assert unchanged_signature()==baseline_sig
assert sum(o.type=='MESH' and not o.name.startswith('T1 ') for o in bpy.data.objects)==baseline_count
# Baseline fixture source assets remain exact. No house sits inside a protected tree footprint.
for h in placements:
 w,d=h['width'],h['depth'];wx,wy=(d,w) if h.get('axis')=='x' else (w,d)
 for t in trees:
  dx=max(abs(h['x']-t['x'])-wx/2-.55,0);dy=max(abs(h['y']-t['y'])-wy/2-.55,0)
  r=(3.3 if t['variant']<4 else 3.65)*t['scale']
  assert dx*dx+dy*dy>=r*r-1e-6,('TREE_CONFLICT',h,t)
for i,h in enumerate(placements):
 xw,yw=(h['depth'],h['width']) if h.get('axis')=='x' else (h['width'],h['depth'])
 for k in placements[i+1:]:
  ww,dd=(k['depth'],k['width']) if k.get('axis')=='x' else (k['width'],k['depth'])
  assert abs(h['x']-k['x'])>(ww+xw)/2+.9 or abs(h['y']-k['y'])>(dd+yw)/2+.9,('HOUSE_OVERLAP',h,k)
write(out/'housing-actual.json',dict(scope='T1 architecture addition only',variant=a.variant,T0_B_baseline_sha=sha(base/'T0-infrastructure.blend'),baseline_mesh_count=baseline_count,baseline_geometry_signature=baseline_sig,baseline_geometry_preserved=True,new_buildings=len(house_rows),houses=house_rows,window_openings=sum(x['window_openings'] for x in house_rows),actual_interior_lights=len(new_lights),new_physical_small_props=0))
print('T1 ACTUAL',len(house_rows),'houses',sum(x['window_openings'] for x in house_rows),'window openings',len(new_lights),'real interior lights',flush=True)
# Camera plan references local original visual decisions only. All six new shots in one world.
def P(id,zone,eye,target,fov,why,frame=1):return dict(id=id,zone=zone,eye=list(eye),target=list(target),fov=fov,why=why,frame=frame)
shots=[
 P('S01-cyan-front','west-road',(-179.4,18.9,1.75),(-173.35,21.1,2.40),70,'f0156 human-scale near cyan wall and yellow four-pane windows'),
 P('S02-cyan-oblique','west-road',(-179.3,13.0,2.25),(-170.,20.0,3.10),68,'f0222 cyan panels, trim, depth, visible front and side'),
 P('S03-park-homes','park-gate',(-23,-12.2,5.0),(-23,19,3.3),76,'f2604 and f2772 houses beyond park lawn and road'),
 P('S04-aerial-houses','west-road',(-129,-12,18.5),(-68,30,5.),65,'f2799 high street and greenbelt with one taller building and varied detached homes'),
 P('S05-mixed-fronts','park-gate',(5,8.15,2.05),(12,21,3.40),66,'f0060 and f2772 detached mixed street facades with low houses and civic'),
 P('S06-cyan-dusk','west-road',(-179.3,13.0,2.25),(-170.,20.0,3.10),68,'same physical opening and warmer evening interior practicals; no equivalent dusk exterior source',2)
]
oldshots=list(env['panoramas']);env['panoramas']=oldshots+shots;env['required_features']=list(dict.fromkeys(env['required_features']+['building']));m['episode']='T1 town architecture on T0 B (environment-only)'
# Existing precedents remain intact; specific housing placement derives already documented prior real-world orientation and original visual evidence.
res=check_world_plan(m,Report());write(out/'world-plan-check.json',res.obj());assert not res.errors,res.obj()
write(out/'world-plan.json',m)
def camera(q):
 data=bpy.data.cameras.new('T1 '+q['id']);o=bpy.data.objects.new(data.name,data);col.objects.link(o);o.location=q['eye'];o.rotation_euler=(Vector(q['target'])-o.location).to_track_quat('-Z','Y').to_euler();data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=18/math.tan(math.radians(q['fov']/2));data.clip_end=2500;data.dof.use_dof=False;return o
cams={q['id']:camera(q) for q in shots}
for q in oldshots:
 o=bpy.data.objects.get(q['id']);assert o;cams[q['id']]=o
sun=bpy.data.lights['T0 afternoon sun'];bg=scene.world.node_tree.nodes.get('Background')
base_sun=(sun.energy,tuple(sun.color));base_world=bg.inputs['Strength'].default_value
old_lamps=[x for x in bpy.data.objects if x.type=='LIGHT' and x.name.startswith('Warm actual lamp light')]
old_em=[]
for ma in bpy.data.materials:
 if ma.use_nodes and 'T1' not in ma.name:
  b=ma.node_tree.nodes.get('Principled BSDF')
  # Only actual preexisting lamp lens; don't modify any ground/window/roof surface.
  if b and ('glass' in ma.name.lower() or 'light' in ma.name.lower()) and b.inputs['Emission Strength'].default_value>.1:old_em.append((b,b.inputs['Emission Strength'].default_value))
def light(frame):
 scene.frame_set(frame)
 if frame==1:
  sun.energy=base_sun[0];sun.color=base_sun[1];bg.inputs['Strength'].default_value=base_world
  for o in new_lights:o.data.energy=22
  for o in old_lamps:o.data.energy=0
  for b,e in old_em:b.inputs['Emission Strength'].default_value=e
 else:
  # early evening still readable, not global overexposure or blue-black night.
  sun.energy=.38;sun.color=(.69,.76,1);bg.inputs['Strength'].default_value=.24
  for o in new_lights:o.data.energy=125
  for o in old_lamps:o.data.energy=95
  for b,e in old_em:b.inputs['Emission Strength'].default_value=2.8
active=(oldshots+shots) if a.full else shots
audit=PropAudit(m,root);rows=[];layouts={}
for q in active:
 light(q['frame']);cam=cams[q['id']];scene.camera=cam;bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 audit.scan(scene,place['id']+':'+q['id'])
 ctx=environment_snapshot(scene,deps,cam,place,1.85/5);eye=cam.matrix_world.translation;fw=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();detail=collision_report(scene,deps,eye,1.85/5,cam,True)
 layouts[place['id']]=world_layout(place,deps);rows.append(dict(id=q['id'],place=place['id'],zone=q['zone'],frame=q['frame'],actor_count=0,scene_token=str(scene.as_pointer()),camera_collision=detail['blocked'],camera_collision_detail=detail,camera=dict(pos=rounded(eye),forward=rounded(fw),fov=q['fov']),context=ctx,image=q['id']+'.png',sha256='pending'))
 print('T1 CAMERA',q['id'],detail['reason'],context_summary(ctx),flush=True)
proof=dict(producer='blender-environment-v1',source_commit=os.getenv('GITHUB_SHA','local'),manifest_digest=digest(m),panoramas=rows,layouts=layouts,prop_proof=audit.finish('world',[place['id']+':'+q['id'] for q in active],require_all=False))
r=Report();verify_prop_evidence(m,proof['prop_proof'],'world',[place['id']+':'+q['id'] for q in active],r,require_all=False)
write(out/'targeted-provenance-check.json',r.obj());write(out/'world-preflight.json',proof)
assert not r.errors,r.obj()
assert not any(q['camera_collision'] for q in rows),'physical camera collision'
if a.preflight:sys.exit(0)
scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=25;scene.eevee.taa_render_samples=12
for q,row in zip(active,rows):
 light(q['frame']);scene.camera=cams[q['id']];scene.render.filepath=str(out/row['image']);bpy.context.view_layer.update();bpy.ops.render.render(write_still=True);row['sha256']=sha(out/row['image']);print('T1_ACTUAL_RENDER',q['id'],row['sha256'],flush=True)
write(out/'world-actual.json',proof)
light(1);scene.camera=bpy.data.objects.get('T0-top-map');assert scene.camera;scene.render.resolution_x=900;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.filepath=str(out/'T1-top-map.png');bpy.ops.render.render(write_still=True)
# Preserve daylight states for editable .blend, dusk camera saved as additional camera.
light(1);scene.camera=cams['S04-aerial-houses'];scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=50
mesh_digest.clear();assert unchanged_signature()==baseline_sig
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'T1-town-houses.blend'))
write(out/'render-finish.json',dict(scope='T1 targeted architecture proof, not whole-world re-authorization or user aesthetic approval',variant=a.variant,source_commit=os.getenv('GITHUB_SHA','local'),run_id=os.getenv('GITHUB_RUN_ID','local'),blender=bpy.app.version_string,images={f.name:sha(f) for f in out.glob('*.png')},blend_sha=sha(out/'T1-town-houses.blend'),parent_sha=sha(base/'T0-infrastructure.blend'),targeted_views=len(rows)))
print('T1_RENDER_COMPLETE',flush=True)
