"""Remove only the manufacturer's separate showroom plinth, and place each real tyre contact on the station apron."""
import bpy,math,json
from mathutils import Vector,Matrix
from places import ground,move_to,rotate_about,bbox,G
def place(objects):
 ped=[o for o in objects if o.name.rsplit(' • ',1)[-1]=='platform'];assert len(ped)==1 and len(ped[0].data.vertices)==1751;body=next(o for o in objects if o.name.endswith(' • Box002'));assert len(body.data.vertices)==7268
 objects=[o for o in objects if o not in ped];bpy.data.objects.remove(ped[0],do_unlink=True)
 # Stop the GitHub render if source naming/layout changes: never guess which part is wheels or platform.
 assert len(objects)==9;at=(-7.17,4.76);floor=ground(*at,z_start=1.2,collection_name=G)
 move_to(objects,(*at,floor),1.53);rotate_about(objects,(*at,floor),25);bpy.context.view_layer.update();corners=[body.matrix_world@v.co for v in body.data.vertices];bottom=min(v.z for v in corners);lo,hi=bbox([body]);c=(lo+hi)/2;inv=Matrix.Rotation(math.radians(-25),3,'Z');groups={}
 for v in corners:
  if v.z>bottom+.012:continue
  p=inv@(v-c);key=(p.x>0,p.y>0);groups.setdefault(key,[]).append(v)
 assert len(groups)==4,[(k,len(v)) for k,v in groups.items()]
 proof=[]
 for k,vs in sorted(groups.items()):
  v=sum(vs,Vector())/len(vs);lowest=min(p.z for p in vs);z=ground(v.x,v.y,z_start=floor+.115,collection_name=G)
  proof.append({'wheel':[int(k[0]),int(k[1])],'xy':[v.x,v.y],'tyre_contact_m':lowest,'pavement_m':z,'gap_m':abs(lowest-z),'source_bottom_vertices':len(vs)})
 assert max(q['gap_m'] for q in proof)<.007,proof
 s=bpy.context.scene;s['EP02_RESCUE_WHEEL_CONTACT']=json.dumps(proof);s['EP02_RESCUE_STAND_REMOVED']=True;return proof
