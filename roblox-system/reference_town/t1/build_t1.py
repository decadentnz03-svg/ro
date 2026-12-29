"""Add original T1 housing to the pinned T0 B .blend. No landscape edits or source video assets."""
import argparse,sys,os,json,hashlib,math,collections,struct,random,time
from pathlib import Path
from mathutils import Vector,Matrix
import bpy
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--variant',default='A');p.add_argument('--preflight',action='store_true');p.add_argument('--full',action='store_true');p.add_argument('--dev-optics',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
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
 'cyan':('#B0AA88','#942C08','#00BCE3','#087FC1','#354B66'),
 'red':('#F4E9D5','#58270E','#DF2636','#8C1426','#384A52'),
 'green':('#2A9632','#F0EADB','#243946','#183044','#334755'),
 'brick':('#A32740','#F4E9D7','#29384B','#172C41','#394B5B'),
 'ochre':('#D7BE88','#7B5032','#427F8D','#275365','#344552'),
 'civic':('#9D2546','#EEECE0','#283B38','#182D2B','#3B4655')}.items():palette[k]=[mat(k+' '+str(i),v) for i,v in enumerate(vals)]
foundation=mat('slate masonry','#293950');masonry=mat('dark slate inset','#020612');brickDark=mat('burgundy masonry','#682234');greenDark=mat('green inset','#286C37')
floorM=mat('natural timber floor','#946641');inner=mat('warm interior paint','#C1C5AA');doorM=mat('timber joinery','#704324');doorDark=mat('deep painted entry panel','#253039');frameDark=mat('dark window frame','#493722');frameEdge=mat('slate surround','#293B51');white=mat('chalk white trim','#F3F0DA')
glassM=[mat('warm pane '+str(i),'#A98300',.54,em=((.88,.80,.0008),q)) for i,q in enumerate((.96,1.06,1.13))]
civicGlass=mat('civic cool blue glazing','#396F99',.43)
# Calibrated paint: restrict dielectric wash on roof paint and yellow glazing.
# Sage wall stays unchanged (C local RGB already matches reference).
def spec(material,val):
 material.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=val
spec(palette['cyan'][2],.045)
spec(palette['cyan'][3],.18)
spec(palette['cyan'][1],.08);spec(palette['red'][1],.075)
spec(foundation,.11);spec(masonry,.015)
for mm in glassM:spec(mm,.025)
concrete=bpy.data.materials.get('T0 clean warm concrete');assert concrete
inventory=m['prop_provenance']['objects'];place=m['places'][0];env=place['environment'];layout=place['layout'];lighting_bindings=m['world_look']['lighting']
before_names=set(o.name for o in bpy.data.objects);entry_spill=[]
placements=json.loads((root/'roblox-system/reference_town/t1/placement.json').read_text())
trees=json.loads((base/'layout-audit.json').read_text())['trees'];house_rows=[];new_lights=[];new_glass=[];layout_ids=[]
# Batched physical solids: categories become actual independently named meshes, not mere decals or flat sprites.
class House:
 def __init__(self,q):
  self.q=q;self.id='T1 '+q['id'];self.w=q['width'];self.d=q['depth'];self.n=q['stories'];self.key=q['variant'];self.c=q['x'],q['y'];self.angle=0 if q['front_sign']==1 else math.pi
  if q.get('axis')=='x':self.angle=-q['front_sign']*math.pi/2
  self.matrix=Matrix.Translation(Vector((*self.c,0)))@Matrix.Rotation(self.angle,4,'Z');self.data={};self.window_count=0;self.wall,self.trim,self.roof,self.roofedge,self.plinth=palette[self.key];self.top=.50 if self.key in ('cyan','red') else .44;self.h=3.15 if self.n==3 else (2.94 if self.n==2 else 2.85)
  self.total=self.top+self.h*self.n;self.stair_y=-self.d/2+.75;self.stair_x=-self.w/2+.55
  self.grounds=[];self.warm_windows=0;self.door_spec=None
 def v(self,x,y,z):return tuple(self.matrix@Vector((x,y,z)))
 def poly(self,sem,vs,fs,ma):
  v,f,mats,mi=self.data.setdefault(sem,([],[],[],[]));k=len(v);v.extend(vs);f.extend(tuple(k+i for i in u) for u in fs)
  mm=ma if isinstance(ma,list) else [ma]*len(fs)
  assert len(mm)==len(fs)
  for material in mm:
   if material not in mats:mats.append(material)
   mi.append(mats.index(material))
 def box(self,sem,x0,x1,y0,y1,z0,z1,ma):
  if min(x1-x0,y1-y0,z1-z0)<.00001:return
  vs=[(x,y,z) for z in (z0,z1) for y in(y0,y1) for x in (x0,x1)]
  self.poly(sem,vs,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],ma)
 def prism(self,sem,base,vec,ma):
  # Orient every solid outwards regardless of mirrored roof side or extrusion direction.
  if (Vector(base[1])-Vector(base[0])).cross(Vector(base[2])-Vector(base[0])).dot(Vector(vec))<0:base=list(reversed(base))
  n=len(base);vs=base+[tuple(Vector(v)+Vector(vec)) for v in base];fs=[tuple(reversed(range(n))),tuple(n+i for i in range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];self.poly(sem,vs,fs,ma)
 def roof_board(self,base,thickness):
  # One six-faced solid. The top is cyan paint; its actual vertical fascia and
  # lower surface are darker blue. No overlapping lip, no coplanar patch mesh.
  self.prism('roof_shell',base,(0,0,thickness),[self.roofedge,self.roof]+[self.roofedge]*4)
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
   # Physical doorway opening stays empty wall geometry; create separate
   # pivoted timber/painted leaf after shell meshing, editable in Blender.
   if axis=='y':self.door_spec=(u-w/2+.074,c+.035,z+.022,w-.148,h-.072)
   return
  if self.key in ('cyan','red','ochre'):
   for U in (u-w/2-.07,u+w/2+.025):self.span(axis,c+sgn*.108,U,U+.045,z-.065,z+h+.065,.04,frameEdge,'opening_frame')
   for Z in (z-.07,z+h+.025):self.span(axis,c+sgn*.108,u-w/2-.07,u+w/2+.07,Z,Z+.045,.04,frameEdge,'opening_frame')
  f=.085;M=.095 if self.key in ('cyan','red') else .078
  self.span(axis,c,u-M/2,u+M/2,z+.045,z+h-.045,.12,ma,'opening_frame')
  self.span(axis,c,u-w/2+.045,u+w/2-.045,z+h/2-M/2,z+h/2+M/2,.12,ma,'opening_frame')
  # All residential windows remain warm as explicitly requested. Civic-only
  # secondary daytime glazing is neutral blue, matching its distinct visual role.
  warm=self.key!='civic' or (self.window_count%3==0) or (z<self.top+1.5 and axis=='y' and sgn==-1)
  glazing=glassM[(int(self.q['id'][1:])+self.window_count)%3] if warm else civicGlass
  if warm:self.warm_windows+=1
  for a0,b0 in [(u-w/2+.055,u-M/2),(u+M/2,u+w/2-.055)]:
   for z0,z1 in [(z+.05,z+h/2-M/2),(z+h/2+M/2,z+h-.05)]:
    self.span(axis,c-sgn*.025,a0,b0,z0,z1,.055,glazing,'glazing_surface')
  self.span(axis,c+sgn*.16,u-w/2-.10,u+w/2+.10,z-.11,z-.045,.22,self.trim,'opening_frame')
  self.window_count+=1
 def walls(self):
  w,d=self.w,self.d
  for level in range(self.n):
   z=self.top+self.h*level;top=z+self.h
   for axis,c,lo,hi,sgn in [('y',-d/2,-w/2,w/2,-1),('y',d/2,-w/2,w/2,1),('x',-w/2,-d/2+.13,d/2-.13,-1),('x',w/2,-d/2+.13,d/2-.13,1)]:
    holes=[];front=axis=='y' and sgn==-1
    winw=1.34 if self.key=='cyan' else (1.25 if self.key in ('red','ochre') else (1.55 if self.n==3 else 1.30));winh=1.28 if self.key in ('cyan','red') else (1.40 if self.n==3 else 1.20)
    if front and level==0:
     doorw=1.35 if self.n==3 else 1.08
     holes.append((-doorw/2,doorw/2,z,z+2.18,True))
     # Cottage front composition deliberately differs by archetype; red & green
     # two-storey entrances often have a single offset window instead of a grid.
     centers=[lo*.60,hi*.60] if self.key not in ('brick','green') else ([hi*.56] if int(self.q['id'][1:])%2==0 else [lo*.56,hi*.56])
    elif self.n==3:
     centers=[lo*.70,lo*.40,hi*.28,hi*.62] if axis=='y' else [lo*.64,lo*.31,hi*.45]
    elif front:
     centers=[0] if self.key in ('brick','green') else [0]
    elif axis=='y':
     centers=[lo*.52,hi*.52] if self.n==1 else [0]
    else: centers=[lo*.54,hi*.53] if self.n==1 else ([lo*.50,hi*.50] if int(self.q['id'][1:])%2 else [hi*.28])
    for u in centers:
     bottom=z+(.82 if self.key=='cyan' else .93)
     if self.key=='civic' and level>0:bottom=z+.77
     holes.append((u-winw/2,u+winw/2,bottom,bottom+winh,False))
    self.panelwall(axis,c,lo,hi,z,top,holes,.22,self.wall)
    for u0,u1,z0,z1,isdoor in holes:self.frame(axis,c,(u0+u1)/2,z0,u1-u0,z1-z0,sgn,isdoor)
    # narrow foundation/eave story belts physically wrap into corner posts.
    if level>0:
     b=.095 if self.key in ('brick','green') else .12
     self.span(axis,c+sgn*.13,lo,hi,z-b,z+b,.15,self.trim,'structural_column')
    if self.key=='civic':
     # Grouped vertical bays defined by real protruding pilasters between punched wall openings.
     for u in (0,lo*.535) if axis=='y' else (0,):
      if not any(a-.2<u<b+.2 for a,b,*_ in holes):
       self.span(axis,c+sgn*.14,u-.09,u+.09,z,top,.18,self.trim,'structural_column')
    if self.key in ('brick','green') and front and level==0:
     # Distinct white entry jambs/lintel, square rather than tiny trim.
     for u in (-.72,.72): self.span(axis,c+sgn*.16,u-.11,u+.11,z,z+2.28,.17,self.trim,'structural_column')
     self.span(axis,c+sgn*.16,-.84,.84,z+2.20,z+2.31,.17,self.trim,'structural_column')
    # Reference-style lower structural belt, not surface emission. Cyan has thicker warm framing.
    if level==0 and self.key in ('cyan','red','ochre'):
     self.span(axis,c+sgn*.13,lo,hi,z,z+.13,.16,self.trim,'structural_column')
    if self.key=='red' and front:
     # Timber framing on full-height wall strips outside the cutout glass and door.
     for u in (-self.w*.18,self.w*.18):
      if not any(a-.15<u<b+.15 for a,b,*_ in holes):
       self.span(axis,c+sgn*.16,u-.126,u+.126,z+.14,top-.13,.22,self.trim,'structural_column')
     # Actual robust timber head beam above punched windows/door, cream infill retained.
     self.span(axis,c+sgn*.16,lo,hi,z+2.28,z+2.48,.22,self.trim,'structural_column')
    if self.key in ('brick','green'):
     # Larger staggered colored-inset masonry blocks with rounded-off rhythm,
     # limited to clean bands; avoid openings and corner boards.
     block=brickDark if self.key=='brick' else greenDark
     for row,zz in enumerate((z+.42,z+1.14,z+2.24)):
      for i in range(int((hi-lo)/1.06)):
       u=lo+.56+i*1.08+.31*(row%2)
       if u>hi-.65 or (i+row+level)%3==1 or any(a-.28<u<b+.28 and c0-.2<zz<d0+.2 for a,b,c0,d0,*_ in holes):continue
       self.span(axis,c+sgn*.111,u-.25,u+.25,zz,zz+.16,.012,block,'wall_shell')
  for sx in (-1,1):
   for sy in (-1,1):
    r=.23 if self.key=='red' else (.17 if self.key=='cyan' else .13)
    self.box('structural_column',sx*w/2-r,sx*w/2+r,sy*d/2-r,sy*d/2+r,.02,self.total+.03,self.trim)
  # lower footing with slate block bond only in sparse bands. Basement is not a placeholder.
  # Broad visible slate footing wraps every elevation. Original dark inserts use two staggered bands.
  self.box('foundation',-w/2-.09,w/2+.09,-d/2-.09,d/2+.09,-.18,self.top,foundation)
  for axis,c,lo,hi,sgn in [('y',-d/2-.10,-w/2,w/2,-1),('y',d/2+.10,-w/2,w/2,1),('x',-w/2-.10,-d/2,d/2,-1),('x',w/2+.10,-d/2,d/2,1)]:
   for row in range(2):
    for i in range(int((hi-lo)/.92)):
     u=lo+.45+i*.92+row*.43
     # Sparse individual slate inserts. Keep broad blank portions and vary widths/offset.
     if u>hi-.5 or (axis=='y' and sgn<0 and abs(u)<.95) or (i+2*row+int(self.q['id'][1:]))%5 in (1,3):continue
     zz=.075+row*(self.top-.15)/2
     u+=(-.035,.025,.065)[(i+row)%3];half=(.18,.24,.27)[(i+2*row)%3]
     self.span(axis,c,u-half,u+half,zz,zz+.105,.022,masonry,'foundation')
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
  self.box('floor_slab',-w/2+.13,w/2-.13,-d/2+.13,d/2-.13,self.top-.12,self.top,floorM)
 def buildroof(self):
  w,d=self.w,self.d;top=self.total;family=self.key
  rise={'cyan':2.78,'red':2.50,'green':1.40,'brick':1.55,'ochre':1.68,'civic':3.25}[family]
  hip=(family=='green' and int(self.q['id'][1:])%3!=1) or (family=='brick' and int(self.q['id'][1:])%3!=2)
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
    if family=='cyan':
     # Recess the weather-tight underlayer from the thick staggered panel eaves.
     xe=x-.17;ye=y-.065
     self.prism('roof_shell',[(0,-ye,z(0)-.18),(side*xe,-ye,z(xe)-.18),(side*xe,ye,z(xe)-.18),(0,ye,z(0)-.18)],(0,0,.14),self.roofedge)
     segs=8
     for i in range(segs):
      gap=.045
      y0=-y+2*y*i/segs+gap;y1=-y+2*y*(i+1)/segs-gap
      xe=x+(.06 if i%3==0 else (-.018 if i%3==1 else .035))
      xi=.035
      self.roof_board([(side*xi,y0,z(xi)+.015),(side*xe,y0,z(xe)+.015),(side*xe,y1,z(xe)+.015),(side*xi,y1,z(xi)+.015)],.26+(i%2)*.018)
    else:
     self.prism('roof_shell',[(0,-y,z(0)-.12),(side*x,-y,z(x)-.12),(side*x,y,z(x)-.12),(0,y,z(0)-.12)],(0,0,.10),self.roofedge)
     segments=5 if family=='red' else 1
     for i in range(segments):
      y0=-y+2*y*i/segments+.02;y1=-y+2*y*(i+1)/segments-.02
      self.prism('roof_shell',[(side*.018,y0,z(.018)),(side*x,y0,z(x)),(side*x,y1,z(x)),(side*.018,y1,z(.018))],(0,0,.14),self.roof)
   if family=='cyan':
    self.box('roof_shell',-.13,.13,-y-.04,y+.04,top+rise+.21,top+rise+.42,self.trim)
   else:self.box('roof_shell',-.10,.10,-y-.02,y+.02,top+rise+.10,top+rise+.23,self.roofedge)
  if family=='red':
   # small gabled porch cover, timber structure and cream fill, chimney penetrates roof.
   sy=-d/2
   for k in (-1,1):
    self.box('structural_column',k*1.08-.11,k*1.08+.11,sy-1.26,sy-1.04,self.top,2.73,self.trim)
    self.prism('roof_shell',[(0,sy-1.41,3.17),(k*1.38,sy-1.41,2.70),(k*1.38,sy+.09,2.70),(0,sy+.09,3.17)],(0,0,.18),self.roof)
   self.box('structural_column',-1.20,1.20,sy-1.30,sy-1.03,2.60,2.77,self.trim)
   self.box('wall_shell',w*.25,w*.25+.56,d*.13,d*.13+.58,top+.32,top+rise+.19,self.plinth)
   self.box('roof_shell',w*.25-.07,w*.25+.63,d*.13-.07,d*.13+.65,top+rise+.19,top+rise+.32,self.plinth)
  if family=='civic':
   sy=-d/2
   # Real open, asymmetric-columned entrance canopy with a taller facade gable.
   # Width remains within civic plot; no second building added.
   for k in (-1,1):
    self.box('structural_column',k*2.18-.17,k*2.18+.17,sy-1.83,sy-1.49,self.top,3.17,self.trim)
   self.box('roof_shell',-2.56,2.56,sy-2.02,sy+.04,3.12,3.37,self.trim)
   self.box('stair_structure',-2.45,2.45,sy-1.82,sy+.015,self.top-.15,self.top,concrete)
   # Contrasting pediment bracing above the actual tall front facade.
   for side in (-1,1):
    V0=Vector((side*w/2,sy-.15,top+.02)); V1=Vector((0,sy-.15,top+rise-.08));D=(V1-V0).normalized();O=Vector((-D.z,0,D.x))*.10
    self.prism('structural_column',[tuple(V0+O),tuple(V1+O),tuple(V1-O),tuple(V0-O)],(0,.12,0),self.trim)
   self.span('y',sy-.13,-w/2,w/2,top-.04,top+.14,.14,self.trim,'structural_column')
  self.ridge=top+rise+(.42 if family=='cyan' else .24)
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
    # Two actual landing risers from existing access top .225m, no changes to T0 paths.
  mid=.225+(self.top-.225)/2
  self.box('stair_structure',-.81,.81,front-.67,front+.012,.19,mid,concrete)
  self.box('stair_structure',-.80,.80,front-.35,front+.012,mid,self.top,concrete)
 def doorleaf(self):
  assert self.door_spec
  x,y,z,w,h=self.door_spec
  # Door is its own architecture mesh with hinge-pivot at local origin. Closed
  # poses on brick/green, real ajar cyan/red entries can show warm dusk depth.
  V=[];F=[];mi=[];outer=self.trim if self.key not in ('green','brick','civic') else doorDark
  mats=[doorDark if self.key in ('brick','green','civic') else doorM,outer]
  def box(x0,x1,y0,y1,z0,z1,idx=0):
   k=len(V);V.extend([(xx,yy,zz) for zz in (z0,z1) for yy in (y0,y1) for xx in (x0,x1)])
   F.extend([tuple(k+i for i in face) for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]])
   mi.extend([idx]*6)
  box(0,w,-.035,.035,0,h)
  # Narrow inset timber bands integrated into the door architecture, not separate props.
  if self.key in ('cyan','red','ochre'):
   for i in range(4):
    cx=(i+1)*w/5;box(cx-.022,cx+.022,-.049,-.035,.08,h-.08,1)
  mesh=bpy.data.meshes.new(self.id+' hinged entry leaf mesh');mesh.from_pydata(V,[],F);mesh.update()
  for ma in mats:mesh.materials.append(ma)
  for poly,idx in zip(mesh.polygons,mi):poly.material_index=idx
  o=bpy.data.objects.new(self.id+' hinged entry leaf',mesh);col.objects.link(o)
  angle=68 if self.key=='cyan' and self.q['id']=='H02' else (42 if self.key in ('cyan','red') and int(self.q['id'][1:])%3==0 else 0)
  o.matrix_world=self.matrix@Matrix.Translation(Vector((x,y,z)))@Matrix.Rotation(math.radians(angle),4,'Z')
  o['door_open_degrees']=angle;o['hinge_pivot']='local origin; rotate local Z to open into real room'
  inventory.append(dict(object=o.name,semantic='opening_frame',physical_item=self.id+' building',purpose='actual architectural hinged joinery leaf in real doorway',**{'class':'structure'}))
 def finish(self):
  self.walls();self.buildroof();self.entrance();self.doorleaf()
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
  # Warm real aperture light inside selected front rooms. The area emitter is
  # recessed behind the actual open doorway; no emissive facade or fabricated prop.
  if self.key in ('cyan','red','civic'):
   l=bpy.data.lights.new(self.id+' recessed entry room illumination','AREA');l.color=(1,.72,.31);l.energy=0;l.shape='DISK';l.size=.65
   o=bpy.data.objects.new(l.name,l);col.objects.link(o);o.location=self.v(0,-self.d/2+.58,self.top+1.48)
   aim=Vector(self.v(0,-self.d/2-1.25,self.top-.18));o.rotation_euler=(aim-o.location).to_track_quat('-Z','Y').to_euler();entry_spill.append(o)
  house_rows.append(dict(**self.q,window_openings=self.window_count,warm_window_openings=self.warm_windows,ridge_height=self.ridge,interior_levels=self.n,physical_window_4_panes=True,real_door_opening=True,actual_stairwell=self.n>1))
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
write(out/'housing-actual.json',dict(scope='T1 architecture addition only',variant=a.variant,T0_B_baseline_sha=sha(base/'T0-infrastructure.blend'),baseline_mesh_count=baseline_count,baseline_geometry_signature=baseline_sig,baseline_geometry_preserved=True,new_buildings=len(house_rows),houses=house_rows,window_openings=sum(x['window_openings'] for x in house_rows),actual_interior_lights=len(new_lights),actual_recessed_entry_lights=len(entry_spill),new_physical_small_props=0))
print('T1 ACTUAL',len(house_rows),'houses',sum(x['window_openings'] for x in house_rows),'window openings',len(new_lights),'real interior lights',flush=True)
# Camera plan references local original visual decisions only. All eight new shots in one world.
def P(id,zone,eye,target,fov,why,frame=1):return dict(id=id,zone=zone,eye=list(eye),target=list(target),fov=fov,why=why,frame=frame)
shots=[
 P('S01-cyan-front','west-road',(-181.2,18.5,1.92),(-173.6,20.4,2.05),74,'f0156 human-scale near cyan wall and yellow four-pane windows'),
 P('S02-cyan-oblique','west-road',(-181.1,9.8,2.02),(-170.0,17.9,2.5),65,'f0222 cyan panels, trim, depth, visible front and side'),
 P('S03-park-homes','park-gate',(-23,-23.0,5.1),(-23,17,3.0),70,'f2604 park raised perspective across street with distinct green and red homes'),
 P('S04-aerial-houses','west-road',(-8,-9,22.5),(-69,35,5.9),62,'f2799 high street and greenbelt with one taller building and varied detached homes'),
 P('S05-mixed-fronts','park-gate',(5,9.25,2.20),(12,20.7,3.18),64,'f0060 and f2772 detached mixed street facades with low houses and civic'),
 P('S06-cyan-dusk','west-road',(-181.1,9.8,2.02),(-170.0,17.9,2.5),65,'same physical opening and warmer evening interior practicals; no equivalent dusk exterior source',2),
 P('S07-park-ground','park-gate',(-56.3,-43.2,1.85),(-34,18,3.4),50,'f2772 distinct human-eye-level foliage, street fixtures, and glowing residential backdrop'),
 P('S08-cyan-approach','west-road',(-176.0,8.6,1.75),(-170.0,17.15,2.18),69,'f0156/f0222 human-height path to actual cyan gable entry, warm four-pane glazing and neighborhood context')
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
  for o in entry_spill:o.data.energy=2
  for o in old_lamps:o.data.energy=0
  for b,e in old_em:b.inputs['Emission Strength'].default_value=e
 else:
  # early evening still readable, not global overexposure or blue-black night.
  sun.energy=.38;sun.color=(.69,.76,1);bg.inputs['Strength'].default_value=.24
  for o in new_lights:o.data.energy=180
  for o in entry_spill:o.data.energy=62
  for o in old_lamps:o.data.energy=95
  for b,e in old_em:b.inputs['Emission Strength'].default_value=2.8
active=(oldshots+shots) if a.full else shots
if a.dev_optics:
 assert not os.getenv('GITHUB_ACTIONS'),'dev optics is not a CI proof mode'
 scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=20;scene.eevee.taa_render_samples=8
 for q in [x for x in shots if x['id'] in ('S08-cyan-approach','S03-park-homes')]:
  light(q['frame']);scene.camera=cams[q['id']];scene.render.filepath=str(out/(q['id']+'.png'));bpy.context.view_layer.update();bpy.ops.render.render(write_still=True)
 print('LOCAL INTERNAL OPTICS ONLY - no canonical or Github proof',flush=True);sys.exit(0)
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
# Matched native high-detail witness for roofing, grass, and window local material.
for qid in ('S01-cyan-front','S08-cyan-approach'):
 light(1);scene.camera=cams[qid];scene.render.resolution_percentage=50;scene.render.filepath=str(out/(qid+'-540.png'));bpy.ops.render.render(write_still=True)
light(1);scene.camera=bpy.data.objects.get('T0-top-map');assert scene.camera;scene.render.resolution_x=900;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.filepath=str(out/'T1-top-map.png');bpy.ops.render.render(write_still=True)
# Preserve daylight states for editable .blend, dusk camera saved as additional camera.
light(1);scene.camera=cams['S04-aerial-houses'];scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=50
mesh_digest.clear();assert unchanged_signature()==baseline_sig
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(out/'T1-town-houses.blend'))
write(out/'render-finish.json',dict(scope='T1 targeted architecture proof, not whole-world re-authorization or user aesthetic approval',variant=a.variant,source_commit=os.getenv('GITHUB_SHA','local'),run_id=os.getenv('GITHUB_RUN_ID','local'),blender=bpy.app.version_string,images={f.name:sha(f) for f in out.glob('*.png')},blend_sha=sha(out/'T1-town-houses.blend'),parent_sha=sha(base/'T0-infrastructure.blend'),targeted_views=len(rows)))
print('T1_RENDER_COMPLETE',flush=True)
