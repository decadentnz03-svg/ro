"""Actual source role placement/pose and affected physical checks from clean reopened native; no render."""
import bpy,json,sys,hashlib,math,collections
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
p=Path(sys.argv[sys.argv.index('--')+1]);s=bpy.context.scene;O=bpy.data.objects
roots={'G':'FR01.Grandma','J':'Redhead','N':'FR01.Neighbor','M':'Mom','B':'Brother','U':'FR01.Uncle','D':'DAD | R6'};heads={'G':'Grandma | Head','J':'Redhead | Head','N':'Neighbor | Head','M':'Mom | Head','B':'Brother | Head','U':'Uncle | Head','D':'R6 | Head'}
cuts=[(1,25,'GJ'),(26,51,'JG'),(52,78,'JBM'),(79,100,'MBU'),(101,130,'NU'),(131,167,'NG'),(168,188,'G'),(189,214,'JG'),(215,234,'J'),(235,271,'GMD')]
rs={k:[o for o in [O[r],*O[r].children_recursive]] for k,r in roots.items()};an={o.name for a in rs.values() for o in a};giftparts=[o for o in O['Paket / Bezug'].children_recursive if o.type=='MESH'];gp={o.name for o in giftparts};gift=O['Früchtekuchen / Karton'];art=[o for o in s.objects if o.type=='MESH' and o.name not in an and o.name not in gp]
face={k:{n.name for n in a if any(t in n.name.lower() for t in ('head','hair','curl','crown','crop','remy','showoff','fine','nope','brain freeze','system crash'))} for k,a in rs.items()}
def bbox(o,d):
 e=o.evaluated_get(d);return [e.matrix_world@Vector(v) for v in e.bound_box]
def ray(org,pt,d):
 v=pt-org;n=v.normalized();q=org.copy()
 for _ in range(32):
  hit,pos,_,_,o,_=s.ray_cast(d,q,n,distance=max(0.,v.length-(q-org).length+.012))
  if not hit:return None
  if not o.hide_render:return o.name
  q=pos+n*.025
 return None
def geo(o,d):
 e=o.evaluated_get(d);m=e.to_mesh()
 try:
  v=[e.matrix_world@q.co for q in m.vertices];ps=[list(x.vertices) for x in m.polygons];return (v,([min(q[k] for q in v) for k in range(3)],[max(q[k] for q in v) for k in range(3)]),BVHTree.FromPolygons(v,ps,all_triangles=False))
 finally:e.to_mesh_clear()
def overlap(a,b):return all(a[0][k]<=b[1][k]+.00001 and b[0][k]<=a[1][k]+.00001 for k in range(3))
def de(a,b):
 z=0.
 for v in a[0]:
  if not all(b[1][0][k]+.00001<v[k]<b[1][1][k]-.00001 for k in range(3)):continue
  q,n,_,di=b[2].find_nearest(v)
  if q is not None and di>.00001 and (v-q).dot(n)<-.000001:z=max(z,di)
 return z
# Exact stock style solid camera containment candidate function on actual geometry.
def inside(o,d,pt):
 bb=bbox(o,d)
 if any(not min(v[i] for v in bb)<pt[i]<max(v[i] for v in bb) for i in range(3)):return False
 e=o.evaluated_get(d);m=e.to_mesh()
 try:
  v=[e.matrix_world@q.co for q in m.vertices];ps=[list(x.vertices) for x in m.polygons];counts=collections.Counter(tuple(sorted((x[i],x[(i+1)%len(x)]))) for x in ps for i in range(len(x)))
  if not counts or any(n!=2 for n in counts.values()):return False
  tree=BVHTree.FromPolygons(v,ps,all_triangles=False);span=max(max(a[k] for a in v)-min(a[k] for a in v) for k in range(3));eps=max(1e-7,span*1e-7);votes=0
  for vl in ((1,.173,.347),(.291,1,.431),(.217,.359,1)):
   r=Vector(vl).normalized();org=pt.copy();hits=0
   for _ in range(len(ps)+1):
    q,*_=tree.ray_cast(org,r)
    if q is None:break
    hits+=1;org=q+r*eps
   votes+=hits%2
  return votes>=2
 finally:e.to_mesh_clear()
rows=[];events=[];support=[];near=[];badinside=[];wrong=[];cropped=[];severe=[];visibility=[]
for f in range(1,272):
 s.frame_set(f);d=bpy.context.evaluated_depsgraph_get();cam=s.camera.evaluated_get(d);org=cam.matrix_world.translation;rr=next(q[2] for q in cuts if q[0]<=f<=q[1]);q={}
 for k in [*rr,'gift']:
  o=O[heads[k]] if k!='gift' else gift;bb=bbox(o,d);mid=sum(bb,Vector((0,0,0)))/8;xy=[world_to_camera_view(s,cam,v) for v in bb];bounds=[min(v.x for v in xy),min(v.y for v in xy),max(v.x for v in xy),max(v.y for v in xy)];hits=[ray(org,pt,d) for pt in [mid,*[mid.lerp(v,.62) for v in bb]]];n=sum(x in (gp if k=='gift' else face[k]) for x in hits);q[k]={'bbox':bounds,'center_x':(bounds[0]+bounds[2])/2,'depth':min(v.z for v in xy),'first_hit_visibility_samples':n}
  if k!='D' and (bounds[0]<0 or bounds[1]<0 or bounds[2]>1 or bounds[3]>1):cropped.append([f,k,bounds])
  if n<(6 if k=='gift' else 3):severe.append([f,k,n,hits])
 if 26<=f<=51 or 189<=f<=214:
  if not q['J']['center_x']<q['G']['center_x']:wrong.append([f,rr])
 if 79<=f<=100:
  if not (q['M']['center_x']<q['U']['center_x'] and q['B']['center_x']<q['U']['center_x'] and q['B']['depth']<min(q['M']['depth'],q['U']['depth'])):wrong.append([f,rr])
 if 101<=f<=130:
  if not q['N']['center_x']<q['U']['center_x']:wrong.append([f,rr])
 rows.append({'f':f,'actual_native_camera':cam.name,'roles':rr,'actual_projected_actor_gift':q})
 for ob in art:
  if inside(ob,d,org):badinside.append([f,ob.name])
 if 79<=f<=100:
  touched=[o for o in rs['B'] if o.type=='MESH' and not o.hide_render];other=[o for k in ('M','U') for o in rs[k] if o.type=='MESH' and not o.hide_render]+art+giftparts
  g={}
  def get(o):
   if o.name not in g:g[o.name]=geo(o,d)
   return g[o.name]
  for x in touched:
   a=get(x)
   for y in other:
    bb=bbox(y,d);bnd=([min(v[k] for v in bb) for k in range(3)],[max(v[k] for v in bb) for k in range(3)])
    if not overlap(a[1],bnd):continue
    b=get(y);ov=a[2].overlap(b[2]);ad=de(a,b);bd=de(b,a)
    if ov or ad>0 or bd>0:events.append({'f':f,'brother':x.name,'other':y.name,'triangle_hits':len(ov),'actor_depth':ad,'other_depth':bd})
  ground=[o for o in art if o.name.startswith(('oak floor','woven rug'))]
  for x in [o for o in touched if o.name.endswith((' | Left Leg',' | Right Leg'))]:
   a=get(x);z=min(v.z for v in a[0]);v=[v for v in a[0] if v.z-z<.003];gaps=[]
   for pt in v:
    for gnd in ground:
     b=get(gnd)
     h,*_=b[2].ray_cast(pt+Vector((0,0,.05)),Vector((0,0,-1)),.10)
     if h is not None:gaps.append(pt.z-h.z)
   support.append({'f':f,'foot':x.name,'actual_support_min_gap':min(map(abs,gaps)) if gaps else None,'max_penetration':max([0.,*[-z for z in gaps]])})
r={'native_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Actual full 271 native camera/role projection and first-hit visibility; targeted new Brother actual foreobserver adjacent collision and floor support only. Source screen-order constraints explicitly checked, no actual rendered visual approval or stock full provider.' ,'rows':rows,'wrong_source_screen_order':wrong,'cropped_noncontextual_dad':cropped,'severe_actual_face_hair_gift_occlusion':severe,'closed_solid_camera_candidates':badinside,'brother_actual_adjacent_mesh_candidates':events,'brother_standing_support':support}
(p/'R8-source-position-preflight.json').write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
print('R8 actual',{'wrong_source_screen_order':len(wrong),'crop':len(cropped),'crop_examples':cropped[:4],'severe':len(severe),'severe_examples':severe[:4],'camera_inside':badinside[:4],'brother_contacts':len(events),'max_depth':max([0,*[max(x['actor_depth'],x['other_depth']) for x in events]]),'support_bad':len([x for x in support if x['actual_support_min_gap'] is None or x['actual_support_min_gap']>.015 or x['max_penetration']>.01])})
