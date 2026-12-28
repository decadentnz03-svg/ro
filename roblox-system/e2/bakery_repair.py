"""One technical story repair: the original CC BY shop was a cutaway demonstration, missing its named mother.
Retain the model and food counter; film from the customer aisle, enclose usable space, enact the line.
"""
import sys,os,math,random
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E))
from places import *
from golden_station import wood_material,wood_uv,tube
def newstage(n,make_actor):
 ob=bakery()
 for o in ob:
  if o.name not in collection(G).objects:collection(G).objects.link(o)
 s=bpy.context.scene;settinglight(s,'bakery')
 plaster=grain('Bakery lime plaster','#d6c6ae','#cbbda6',2.4);teal=mat('Bakery blue painted millwork','#42676b',.67);linen=mat('Flour sack linen','#daceaf',.85);nav=mat('Printed ink on shop sign','#294c50',.53);iv=mat('Vintage sign warm white','#eee3cb',.68);copper=mat('Brass bread rail','#9f885b',.44,.49);ink=mat('Forged iron','#38494b',.63,.29);wood=wood_material(Path(os.environ['EP02_WORK_TEXTURES']))
 floor=ground(.90,1.35,z_start=.84,collection_name=G)
 # Keep source 0.3m tile platform and make the front entry a continuous true walkable interior surface.
 deck=block('Bakery oak entrance extension',(4.78,1.72,.12),(0,-.79,floor-.061),wood,g=G);wood_uv(deck,0)
 block('Right shop wall',(.15,6.70,3.34),(2.43,1.71,floor+1.67),plaster)
 block('Right blue dado',(.042,6.62,.90),(2.338,1.70,floor+.45),teal)
 block('Dado beaded cap',(.072,6.70,.071),(2.312,1.70,floor+.91),wood)
 block('Back wall complete',(4.96,.115,3.39),(.01,4.98,floor+1.69),plaster)
 block('Front left return',(.27,2.12,3.39),(-2.43,-.72,floor+1.69),plaster)
 # The only opening is the real front glazing to the street, behind the customer camera. No naked display-grid sky beyond the bakery.
 for x,ww in [(-1.78,1.37),(2.19,.50)]:block('Daylight window jamb',(ww,.14,3.37),(x,-1.62,floor+1.685),plaster)
 block('Glazing upper lintel',(4.77,.14,.59),(0,-1.62,floor+3.08),plaster);block('Glazing lower reveal',(4.75,.14,.65),(0,-1.62,floor+.325),teal)
 block('Bakery vaulted slab ceiling',(5.05,6.90,.13),(0,1.66,floor+3.39),mat('Warm ceiling','#ddd3c1',.88))
 for y in (-.75,1.55,4.18):block('Painted ceiling joist',(4.85,.12,.13),(0,y,floor+3.28),teal,bev=.012)
 # Stockroom partition directly on the scanned shop floor with a walkable opening behind the counter.
 sx=-1.12;sy=3.90;w=.86;hh=2.05
 for x in (sx-w/2-.034,sx+w/2+.034):block('Store room door jamb',(.086,.16,hh+.11),(x,sy,floor+hh/2+.035),teal,bev=.013)
 block('Stockroom transom',(1.05,.175,.12),(sx,sy,floor+hh+.036),teal,bev=.010)
 block('Back room return right',(.85,.13,2.69),(sx+.96,sy+.055,floor+1.345),plaster)
 block('Back room over door',(1.04,.13,.53),(sx,sy+.05,floor+hh+.345),plaster)
 b=block('Stockroom sign face',(.56,.027,.205),(sx,sy-.092,floor+hh+.035),nav,bev=.011);flat('KHO',(sx,sy-.111,floor+hh+.034),.185,iv)
 hinge=empty('Functional bakery warehouse door hinge',(sx-w/2,sy+.040,floor))
 panel=block('Painted swinging stockroom door',(w-.050,.057,hh-.046),(sx,sy+.041,floor+hh/2),mat('Blue pantry door','#68817b',.65),bev=.014);bpy.context.view_layer.update();parent(panel,hinge)
 for dx in (-.228,.227):
  strip=block('Warehouse door stile',(.031,.019,1.81),(sx+dx,sy-.003,floor+1.0),teal);bpy.context.view_layer.update();parent(strip,hinge)
 knob=sphere('Stockroom brass lever',(sx+.294,sy-.025,floor+1.03),(.044,.052,.044),copper);bpy.context.view_layer.update();parent(knob,hinge)
 for fr,ang in [(1,30),(max(3,n//3),74),(n,78)]:hinge.rotation_euler.z=RAD(ang);hinge.keyframe_insert('rotation_euler',frame=fr)
 # Licensed bakery model contains the actual counter, shelving, baked display and window at physical coordinates.
 # Add service face only to customer-side vertical return, preserving source food displays and wood fascia.
 for y in (.95,1.96,2.98):
  block('Counter painted inset face',(.035,.89,.46),(.008,y,.91),teal,bev=.013)
  block('Counter brass bead',(.038,.91,.024),(.012,y,1.147),copper,bev=.003)
 # Independent readable shop name; two actual structural hangers and flat print. Front normal -Y.
 sx2=.41;sy2=4.545
 for x in (sx2-.63,sx2+.63):tube('Baker sign suspension',[(x,sy2,floor+3.30),(x,sy2,2.97)],.013,ink)
 block('Shop sign plywood face',(1.76,.052,.53),(sx2,sy2,2.76),nav,bev=.028);flat('LÒ BÁNH',(sx2,sy2-.033,2.825),.292,iv);flat('BÁNH MỖI SÁNG',(sx2,sy2-.033,2.595),.123,mat('Wheat ink','#dfc27d'))
 # Additional little stack of flour bags in the actual 0.9m-deep back room.
 for i,(xx,yy) in enumerate([(-1.33,4.43),(-.88,4.54),(-1.14,4.48)]):
  o=sphere('Linen flour sack',(xx,yy,floor+.16+(i==2)*.25),(.28,.20,.16),linen);o.rotation_euler.z=(-.2+i*.15)
 # Real, readable actor in the doorway, not a stationary shop diorama. Threshold/range are measured, and the public original rig is used.
 mom=make_actor('MẸ',-1.12,4.03,-141,'#95624c',gesture='offer',walk=(0,-1.59),up=floor+.43)
 # A small tray of fresh loaves follows the action and settles on the photographed model’s actual counter surface.
 tx=-.33;ty=2.46;top=ground(tx,ty,z_start=1.85,collection_name=G);tray=empty('Tray carrier',(-.80,3.74,1.31))
 board=block('Bread board with oak grain',(.47,.35,.028),(-.80,3.74,1.31),wood,bev=.012);wood_uv(board,2);bpy.context.view_layer.update();parent(board,tray)
 crust=grain('Golden brown flour crust','#be8a56','#a26a42',18);score=mat('Flour bread score','#ddbf8c',.90)
 for i,(dx,dy) in enumerate([(-.105,-.075),(.101,-.044),(0,.095)]):
  roll=sphere('Fresh bakery loaf',(-.80+dx,3.74+dy,1.38),(.091,.061,.054),crust);roll.rotation_euler.z=.21*i;bpy.context.view_layer.update();parent(roll,tray)
  for j in (-.031,.023):
   slit=tube('Bread scoring',[( -.80+dx+j-.011,3.74+dy-.019,1.424),(-.80+dx+j+.014,3.74+dy+.016,1.429)],.0028,score);bpy.context.view_layer.update();parent(slit,tray)
 for frame,at in [(1,(-.80,3.74,1.31)),(n//2,(-.72,2.95,1.38)),(int(n*.82),(tx,ty,top+.064)),(n,(tx,ty,top+.016))]:
  tray.location=at;tray.keyframe_insert('location',frame=frame)
 lamp('Wide actual front window daylight',(1.13,-1.05,2.66),(-1.00,2.38,1.27),480,(.90,.94,1),2.65)
 lamp('Warm indirect counter light',(-1.63,.79,2.99),(-.46,2.66,1.27),92,(1,.78,.56),1.62)
 # Portrait orientation, customer eye height; original shelf, counter, mother and door recess share the view, never raw outside walls.
 return (-.81,2.66,1.64),(1.32,-.47,floor+1.54),26,[mom]
