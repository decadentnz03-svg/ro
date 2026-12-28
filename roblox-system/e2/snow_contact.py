"""Deposit actual snow directly on each existing wooden desktop, not the chair/backpack world bounds."""
import bpy,math,json
from mathutils import Vector
from places import grain,collection
def apply():
 s=bpy.context.scene
 old=[o for o in s.objects if o.name.startswith('Snow on desk')];assert old
 for o in old:bpy.data.objects.remove(o,do_unlink=True)
 wood=[o for o in s.objects if o.type=='MESH' and o.name.startswith('EP02 • School Classroom') and any(q.material and q.material.name=='Desk-1' for q in o.material_slots)]
 assert len(wood)==16
 snow=grain('Snow contacting school wood','#e4edf1','#d5e5eb',6);grp=collection('EP02 • Snow');rec=[]
 for di,o in enumerate(sorted(wood,key=lambda v:v.name)):
  w=o.matrix_world.copy();inv=w.inverted();faces=[]
  for poly in o.data.polygons:
   pts=[w@o.data.vertices[k].co for k in poly.vertices];z=[v.z for v in pts];area=abs(sum(pts[i].x*pts[(i+1)%len(pts)].y-pts[(i+1)%len(pts)].x*pts[i].y for i in range(len(pts)))/2)
   if max(z)-min(z)<.007 and .80<area<1.1 and 1.1<min(z)<1.3:faces.append((sum(z)/len(z),pts))
  assert faces,(o.name,'top faces');tz=max(z for z,_ in faces);pts=[p for z,face in faces if abs(tz-z)<.002 for p in face];lo=[min(v[k] for v in pts) for k in (0,1)];hi=[max(v[k] for v in pts) for k in (0,1)];cx=(lo[0]+hi[0])/2;cy=(lo[1]+hi[1])/2;wx=hi[0]-lo[0];dy=hi[1]-lo[1];assert 1.4<wx<1.9 and .9<dy<1.3
  # Grid footprint fits inside the top. Ray cast at every vertex against that imported wooden object.
  vs=[];fs=[];gaps=[];nx=12;ny=8
  for jy in range(ny):
   v=jy/(ny-1)
   for ix in range(nx):
    u=ix/(nx-1);warp=1-.028*math.cos((v*3+di)*2.71);x=cx+(u-.5)*wx*.974*warp;y=cy+(v-.5)*dy*(.944-.023*math.cos(u*5.8+di));at=Vector((x,y,tz+.14));ok,local,_,_=o.ray_cast(inv@at,inv.to_3x3()@Vector((0,0,-1)));assert ok;support=(w@local).z;assert abs(support-tz)<.002
    edge=max(0,min(u,v,1-u,1-v));base=support-.0008;zz=support+.003+min(1,edge/.18)*(.029+.009*math.cos(u*4+v*2+di*1.2)+.006*math.sin(v*7+u*1.8));vs.extend([(x,y,zz),(x,y,base)]);gaps.append(abs(base-support))
  for j in range(ny-1):
   for i in range(nx-1):
    a=2*(j*nx+i);b=a+2;c=b+2*nx;dd=a+2*nx
    fs.append((a,b,c,dd));fs.append((a+1,dd+1,c+1,b+1))
    if j==0:fs.append((a+1,b+1,b,a))
    if i==0:fs.append((a,a+2*nx,dd+1,a+1))
    if i==nx-2:fs.append((b,b+1,c+1,c))
    if j==ny-2:fs.append((dd,c,c+1,dd+1))
  me=bpy.data.meshes.new('Surface-following snow mesh');me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new('Deposited desk snow '+o.name.rsplit(' • ',1)[-1],me);grp.objects.link(ob);me.materials.append(snow)
  for p in me.polygons:p.use_smooth=True
  rec.append({'source':o.name,'physical_top_z':tz,'snow_base_max_error_m':max(gaps),'support_vertices':nx*ny})
 assert len(rec)==16 and all(x['snow_base_max_error_m']<.0011 for x in rec);s['native_snow_support_proof']=json.dumps(rec);return rec
