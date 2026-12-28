"""Repair the source showroom transparency on existing architecture, not the look of other sets."""
import bpy,math
from places import mat,grain,block,lamp,flat,collection,Vector
def apply():
 src=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('EP02 • School Classroom (CC BY) • ')]
 wall=grain('Classroom original plaster, opaque','#d3c7b2','#c8bda9',11);roof=mat('Classroom actual ceiling, opaque','#e1ded4',.91)
 replaced={'wall':0,'roof':0,'foreign_flag':0}
 for ob in src:
  for slot in ob.material_slots:
   name=slot.material.name if slot.material else ''
   if name=='wall':slot.material=wall;replaced['wall']+=1
   elif name=='Material.048':slot.material=roof;replaced['roof']+=1
   elif name=='Material.034':slot.material=mat('Original geography sheet cream','#efdfbb',.92);replaced['foreign_flag']+=1
 assert replaced=={'wall':4,'roof':1,'foreign_flag':1},replaced
 # Source face measured x=2.375..5.008, z=2.505..4.190. All print stays in its existing panel.
 page=mat('Matte map paper','#e4d7b0',.9);green=mat('Relief contour ink','#8c9f76',.91);rav=mat('Geography stream ink','#65929b',.87);ink=mat('Map caption ink','#314c4d',.88)
 block('Printed map, old imported flag removed',(2.60,.016,1.65),(3.69,12.410,3.35),page)
 def strip(name,a,b,m,w):
  x=(a[0]+b[0])/2;z=(a[1]+b[1])/2;ln=math.hypot(b[0]-a[0],b[1]-a[1])
  ob=block(name,(ln,.005,w),(x,12.394,z),m);ob.rotation_euler.y=-math.atan2(b[1]-a[1],b[0]-a[0])
 for offset in [-.13,0,.13]:
  points=[(2.55,3.25+offset),(2.93,3.43+offset),(3.37,3.19+offset),(3.94,3.52+offset),(4.82,3.38+offset)]
  for a,b in zip(points,points[1:]):strip('Printed contours on geography worksheet',a,b,green,.018)
 pts=[(2.68,3.61),(3.13,3.37),(3.33,3.18),(3.66,3.08),(3.92,2.88),(4.61,2.73)]
 for a,b in zip(pts,pts[1:]):strip('Printed stream on geography worksheet',a,b,rav,.043)
 flat('BẢN ĐỒ THUNG LŨNG',(3.69,12.382,3.910),.174,ink)
 # Internal diffuse illumination: original transparent cutaway wrongly lent direct sky illumination through its roof.
 # Four genuine source fluorescent fixtures are retained. These broad lights emulate their bounce inside the now-opaque shell.
 cold=abs(bpy.context.scene.view_settings.exposure-.12)<.025
 for x,y in [(2.36,1.04),(7.02,6.53)]:
  lamp('Practical bounce under existing classroom fixture',(x,y,4.76),(x+.18,y+.25,0),360 if cold else 520,(.77,.85,1) if cold else (1,.91,.78),3.5)
 s=bpy.context.scene;s['EP02_CLASS_REPAIR']='4 original wall slots and 1 original ceiling slot opaque; no modification to window glass, desks, cameras or performers.'
 return replaced
