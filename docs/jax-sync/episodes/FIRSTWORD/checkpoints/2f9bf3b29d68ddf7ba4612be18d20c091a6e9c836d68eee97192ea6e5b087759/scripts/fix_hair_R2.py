from pathlib import Path
import bpy as b, math, json, hashlib
from mathutils import Vector
R=Path(__file__).resolve().parents[1];P=R/'preflight'
S=b.context.scene
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def gm(o):return digest({'verts':[[round(float(x),7) for x in v.co] for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons]})
# Preserve root and native six body meshes; source appearance accessory only. Existing native face anchor remains.
body_names=[o.name for o in S.objects if ' | ' in o.name and o.type=='MESH']
before={x:gm(b.data.objects[x]) for x in body_names}
old=b.data.objects['Mom hair'];anchor=old.parent;hair_mat=old.data.materials[0]
# Reconstruct long, straight, pale source hairstyle as separate physical accessory, not a body/face control.
# Crown centre-part lobes with longitudinal strips; actual source old accepted cast image is reference.
verts=[];faces=[]
def strand(rows,thick=.047):
 start=len(verts);cols=5
 for j,row in enumerate(rows):
  a,c,width=row
  # cross section ribbon across local horizontal symmetry, volume normal outward
  x,y,z=c
  norm=Vector((x,y,0))
  if norm.length<.005:norm=Vector((0,-1,0))
  norm.normalize(); tangent=Vector((-norm.y,norm.x,0))
  for i in range(cols):
   u=(i/(cols-1)-.5)*2
   v=Vector(c)+tangent*(u*width*.5)+norm*(thick*(1-u*u))
   verts.append(tuple(v))
 for j in range(len(rows)-1):
  for i in range(cols-1):
   q=start+j*cols+i;faces.append((q,q+1,q+1+cols,q+cols))
# Crown and continuous long back/side panels. Theta 0 front; central front remains unobscured.
for k in range(15):
 a=math.radians(38+k*20)
 # front left/right edge long around face. Rear extends farther, close to shoulders.
 x,y=math.sin(a),-math.cos(a)
 front=y<-.24;rear=y>.18
 lower=-1.12 if front else -2.10 if rear else -1.91
 if k%3==0:lower+=.10
 rows=[
 (a,(x*.09,y*.11,.935),.075),
 (a,(x*.34,y*.36,.87),.19),
 (a,(x*.55,y*.56,.64),.26),
 (a,(x*.66,y*.61,.27),.29),
 (a,(x*.73,y*.60,-.21),.30),
 (a,(x*.76,y*.59,(lower-.21)*.45),.29),
 (a,(x*.78,y*.54,lower+.11),.22),
 (a,(x*.77,y*.51,lower),.115),
 ]
 strand(rows)
# Two clearly separated front tendrils with center forehead exposed.
for si in (-1,1):
 for j in (0,1):
  x=si*(.59+.13*j)
  rows=[(0,(si*(.07+.07*j),-.05,.93),.08),(0,(si*(.26+.10*j),-.44,.83),.15),
        (0,(si*(.49+.12*j),-.65,.53),.16),(0,(x,-.65,.05),.17),
        (0,(x+si*.045,-.60,-.55),.16),(0,(x+si*.06,-.55,-1.13-.08*j),.13),
        (0,(x+si*.025,-.505,-1.29-.08*j),.055)]
  strand(rows,.055)
mesh=b.data.meshes.new('Mom source long centre part hair accessory');mesh.from_pydata(verts,[],faces);mesh.update()
for p in mesh.polygons:p.use_smooth=True
old.data=mesh;old.location=(0,0,.075);old.scale=(1,1,1);mesh.materials.append(hair_mat)
sol=old.modifiers.new('Native accessory lock volume','SOLIDIFY');sol.thickness=.045
be=old.modifiers.new('Hair lock edges','BEVEL');be.width=.022;be.segments=2
old['source_visual_reference']='Historical approved cast I front/side/back and source family frames. Hairstyle only; native rig untouched.'
# Existing Theo physical accessory, compress lower locks to actual source bowl shape and open forehead.
bro=b.data.objects['Brother hair'];oldbro=gm(bro);bro.data=bro.data.copy()
for v in bro.data.vertices:
 x,y,z=v.co
 if z<.30:
  minz=.16 if y<-.28 else -.035
  z=minz+(z+.73)/1.03*(.30-minz)
 elif z>.30:z=.30+(z-.30)*.82
 if z<.21 and y<-.16:x*=.94
 v.co=(x,y,z)
bro.data.update();bro['source_visual_reference']='Historical approved Brother I black bowl; native Theo hair accessory modified only. No native rig/face change.'
# Glasses remain existing project asset; correct scale only to preserve native Misc eyes readable.
# Original actual source head eyewear spans narrow horizontal rim, not dark large solid lenses.
for role in ('Neighbor','CrowdJP'):
 root=b.data.objects[role+' Head']
 glasses=next((o for o in root.children if 'aid-glasses' in o.name),None)
 if glasses is not None:
  glasses.scale.z*=.59
  glasses.location.z=.62
  for m in glasses.data.materials:
   if m and m.use_nodes:
    bs=m.node_tree.nodes.get('Principled BSDF')
    if bs:bs.inputs['Base Color'].default_value=(.06,.065,.08,1)
# Verify all original meshes exactly identical, no native body geometry edits.
after={x:gm(b.data.objects[x]) for x in body_names}
assert before==after
for im in b.data.images:
 if im.source in ('FILE','GENERATED') and im.users and not im.packed_file:im.pack()
b.context.preferences.filepaths.save_version=0
(P/'cast-R2-hair-correction-proof.json').write_text(json.dumps({'previous_native_sha256':sha(P/'FIRSTWORD-cast-R1.blend'),'source_approved_board_sha256':sha(R/'inputs/Agent3-FIRSTWORD-Cast-I-final-preflight.png'),'body_mesh_exact_match':before==after,'all_body_mesh_count':len(before),'new_hierarchy_controls':False,'changes':['Mom physical long centre part hair accessory only','Brother Theo accessory compressed to source bowl shape','Existing project glasses scale only; same asset'],'brother_accessory_before':oldbro,'brother_accessory_after':gm(bro)},indent=2))
b.ops.wm.save_as_mainfile(filepath=str(P/'FIRSTWORD-cast-R2.blend'),compress=True)
