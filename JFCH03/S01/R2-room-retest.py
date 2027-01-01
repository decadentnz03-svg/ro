"""Actual reopened source-fixed R1/R2 trajectory equality and native depth+support measurement.
Only targeted CPU inspection; no render or heavy stock snapshot duplication."""
import bpy as b,hashlib,json,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as T
D=Path(__file__).resolve().parent;arg=sys.argv[-1];s=b.context.scene;O=b.data.objects
base_inv=json.loads((D.parent/'job'/'inventory.json').read_text())
fixed=set(p['object']for a in base_inv['actors'].values()for p in a['parts'])|set(base_inv['cameras'])|set(base_inv['prop_anchors'].values())
# Prop child layers and original nonphysical hearts unchanged as well.
fixed|={o.name for o in s.objects if o.name.startswith(('Opening alphabet ','Hund falsch ','Papa falsch ','Affection heart '))}
fixed=sorted(fixed);H=hashlib.sha256();clock=[]
def mat(m):return [round(float(v),8)for row in m for v in row]
def evalgeom(o,d):
 e=o.evaluated_get(d);m=e.to_mesh();vs=[e.matrix_world@v.co for v in m.vertices];fs=[tuple(p.vertices)for p in m.polygons];e.to_mesh_clear();return vs,fs
def tree(o,d):vs,fs=evalgeom(o,d);return T.FromPolygons(vs,fs),vs
FLOOR=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('Eiche · Parkett','Eiche · Vorderparkett','Echtholz-Unterboden'))]
fns=['Redhead | Left Leg','Redhead | Right Leg','Sister · snow leg','Sister · snow leg.001','Mom | Left Leg','Mom | Right Leg','Left Leg | sculpt','Right Leg | sculpt','Dog foot','Dog foot.001','Dog foot.002','Dog foot.003']
support={};rays={};coverage=[]
for n in range(140):
 s.frame_set(n+1);b.context.view_layer.update();d=b.context.evaluated_depsgraph_get();c=s.camera.evaluated_get(d)
 for name in fixed:
  o=O[name];e=o.evaluated_get(d);row=[n,name,mat(e.matrix_world),bool(e.hide_render),bool(o.hide_viewport)]
  if o.type=='ARMATURE':row.append([(x.name,mat(x.matrix))for x in e.pose.bones])
  if o.type=='CAMERA':
   cd=e.data;row.append([cd.type,cd.lens,cd.sensor_width,cd.sensor_height,cd.sensor_fit,cd.clip_start,cd.clip_end])
  H.update(json.dumps(row,separators=(',',':'),ensure_ascii=False).encode())
 if n in [0,20,41,50,70,100,115,127,139]:
  # Reuse stock exact 5-ray geometry procedure. No synthetic art hit; actual ray cast.
  w=c.matrix_world;orig=w.translation;cd=c.data;local=cd.view_frame(scene=s);mx=sum(v.x for v in local)/4;my=sum(v.y for v in local)/4;mz=sum(v.z for v in local)/4;dx=(max(v.x for v in local)-min(v.x for v in local))*.30;dy=(max(v.y for v in local)-min(v.y for v in local))*.30
  hitlist=[]
  for u,v in ((0,0),(1,1),(-1,1),(1,-1),(-1,-1)):
   di=(w.to_quaternion()@V((mx+dx*u,my+dy*v,mz))).normalized();found,p,no,i,o,m=s.ray_cast(d,orig,di,distance=cd.clip_end)
   hitlist.append({'object':o.name if found else None,'category':'art' if found and o.name not in fixed else 'actor_or_none','depth':round((p-orig).length,6) if found else None})
  rays[str(n)]=hitlist
 if n in [0,42,58,82,115,139]:
  # Actual evaluated floor only BVHs avoid self-rays and include board seams/underlayer.
  floorTree={o.name:tree(o,d)[0]for o in FLOOR}
  floorBB={o.name:[o.evaluated_get(d).matrix_world@V(x)for x in o.evaluated_get(d).bound_box]for o in FLOOR}
  bb={k:[min(v.x for v in p),max(v.x for v in p),min(v.y for v in p),max(v.y for v in p)]for k,p in floorBB.items()}
  for name in fns:
   obj=O[name];vs,_=evalgeom(obj,d);mn=min(v.z for v in vs);sel=[v for v in vs if v.z<=mn+.012]
   g=[]
   for q in sel:
    for k,j in floorTree.items():
     a=bb[k]
     if not a[0]-.001<=q.x<=a[1]+.001 or not a[2]-.001<=q.y<=a[3]+.001:continue
     p,*_=j.ray_cast(q+V((0,0,.10)),V((0,0,-1)),.20)
     if p is not None:g.append((q.z-p.z,k))
   support.setdefault(name,[]).append({'n':n,'actual_evaluated_min_world_z':round(mn,7),'foot_low_vertices':len(sel),'nearest_floor_gap':round(min([abs(x[0])for x in g],default=999),7),'floor_hits':len(g),'actual_support_surfaces':sorted({k for q,k in g if abs(q)<=.015})})
clock=[(m.name,m.frame,m.camera.name)for m in s.timeline_markers]
doc={'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'motion_and_visibility_digest':H.hexdigest(),'fixed_related_object_count':len(fixed),'fixed_evaluated_rows':140*len(fixed),'camera_cut_and_frames':clock,'sampled_actual_stock_camera_rays':rays,'all_scene_scope_ordinals':140,'actual_foot_support':support}
(D/(arg+'.json')).write_text(json.dumps(doc,indent=2,ensure_ascii=False));print(arg,H.hexdigest(),{k:len({x['object']for x in v if x['category']=='art'})for k,v in rays.items()})
