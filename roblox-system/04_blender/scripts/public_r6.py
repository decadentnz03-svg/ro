"""Original distributable R6-like cast, compatible with existing 13-FK contract.
No imported user rig, Roblox catalog mesh/texture, or HD face in this adapter.
"""
import bpy,math,numpy as np
from mathutils import Vector,Matrix
from common import collection,material,cube,lm
from rigs import FK
FACE={}
def public_face_material(expression,eye_color='#202c3e'):
 key=(expression,eye_color)
 if key in FACE:return FACE[key]
 s=128;x,y=np.meshgrid(np.linspace(0,1,s),np.linspace(0,1,s));arr=np.zeros((s,s,4),dtype=np.float32)
 def paint(mask,col):
  arr[mask]=lm(col)
 for cx in [.34,.66]:
  paint(((x-cx)/.115)**2+((y-.64)/.16)**2<1,'#f8f4e5')
  px=cx+(0.012 if expression=='concern' else 0)
  paint(((x-px)/.058)**2+((y-.64)/.101)**2<1,eye_color)
  paint(((x-px+.014)/.018)**2+((y-.675)/.025)**2<1,'#ffffff')
  if expression in ('concern','surprise'):
   sign=1 if cx<.5 else -1
   paint((np.abs(y-(.83+sign*.28*(x-cx)))<.014)&(np.abs(x-cx)<.10),eye_color)
 if expression in ('surprise','concern'):
  paint(((x-.50)/(.105 if expression=='surprise' else .13))**2+((y-.29)/(.105 if expression=='surprise' else .035))**2<1,eye_color)
 else:
  arc=.27+.90*(x-.50)**2
  paint((np.abs(y-arc)<.022)&(np.abs(x-.50)<.18),eye_color)
 im=bpy.data.images.new('Original face '+expression,width=s,height=s,alpha=True);im.pixels.foreach_set(arr.flatten());im.pack()
 mat=material('Original printed face '+expression,'#ffffff',.85);mat.surface_render_method='DITHERED'
 n=mat.node_tree.nodes;l=mat.node_tree.links;tex=n.new('ShaderNodeTexImage');tex.image=im;pr=n.get('Principled BSDF');l.new(tex.outputs['Color'],pr.inputs['Base Color']);l.new(tex.outputs['Alpha'],pr.inputs['Alpha'])
 FACE[key]=mat;return mat
def bind(ob,arm,bone):
 # Explicit bone-parent inverse at rest, avoid hundreds of forced dependency-graph rebuilds.
 w=ob.matrix_basis.copy()
 pb=arm.pose.bones[bone];parent=arm.matrix_world@pb.matrix@Matrix.Translation(Vector((0,pb.length,0)))
 ob.parent=arm;ob.parent_type='BONE';ob.parent_bone=bone;ob.matrix_parent_inverse=parent.inverted_safe();ob.matrix_basis=w
 return ob
def part(name,size,loc,mat,coll,arm,bone,bevel=0):
 sx,sy,sz=(v/2 for v in size);me=bpy.data.meshes.new(name)
 me.from_pydata([(-sx,-sy,-sz),(sx,-sy,-sz),(sx,sy,-sz),(-sx,sy,-sz),(-sx,-sy,sz),(sx,-sy,sz),(sx,sy,sz),(-sx,sy,sz)],[],[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)])
 me.update();me.materials.append(mat);o=bpy.data.objects.new(name,me);coll.objects.link(o);o.matrix_basis=Matrix.Translation(Vector(loc))
 if bevel:
  mod=o.modifiers.new('Small rounded game edge','BEVEL');mod.width=bevel;mod.segments=2
  mod=o.modifiers.new('Stable smooth normal','WEIGHTED_NORMAL');mod.keep_sharp=True
 return bind(o,arm,bone)
def make_actor(name,skin,shirt,pants,hair,height=1.8,monster=False):
 coll=collection('Actor • '+name);armature=bpy.data.armatures.new('Original FK armature '+name)
 arm=bpy.data.objects.new('Rig • '+name,armature);coll.objects.link(arm)
 bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
 root=armature.edit_bones.new('Root');root.head=(0,0,.80);root.tail=(0,0,1.20)
 def bone(n,head,tail,parent):
  b=armature.edit_bones.new(n);b.head=head;b.tail=tail;b.parent=armature.edit_bones[parent];return b
 bone('Head',(0,0,1.42),(0,0,1.85),'Root')
 for side,sgn in [('L',1),('R',-1)]:
  xx=sgn*.45;lx=sgn*.17
  bone('Upperarm.'+side,(xx,0,1.45),(xx,0,1.15),'Root');bone('Lowerarm.'+side,(xx,0,1.15),(xx,0,.96),'Upperarm.'+side);bone('Hand.'+side,(xx,0,.96),(xx,0,.80),'Lowerarm.'+side)
  bone('Upperleg.'+side,(lx,0,.85),(lx,0,.48),'Root');bone('Lowerleg.'+side,(lx,0,.48),(lx,0,.13),'Upperleg.'+side);bone('Foot.'+side,(lx,0,.13),(lx,.105,.035),'Lowerleg.'+side)
 bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
 assert set(FK)<=set(arm.pose.bones.keys())
 sk=material(name+' Skin',skin,.66);top=material(name+' Shirt',shirt,.75);bot=material(name+' Pants',pants,.76);shoe=material(name+' Shoe','#26313b' if not monster else '#1f2941',.66);hr=material(name+' Hair',hair,.8)
 stripe=material(name+' Shirt emblem','#ebefdb' if not monster else '#24354d',.72)
 part('Torso',(.62,.36,.58),(0,0,1.145),top,coll,arm,'Root',.008)
 if not monster:
  part('Original chest stripe',(.44,.008,.065),(0,.184,1.29),stripe,coll,arm,'Root')
  part('Original collar',(.20,.009,.075),(0,.185,1.385),stripe,coll,arm,'Root')
 part('Head',(.45,.425,.43),(0,0,1.65),sk,coll,arm,'Head',.055)
 if not monster:
  variant={'AN':1,'BA':0,'MA':3,'NGOAI':2,'CO':2,'GUARD':0,'CHILD':3}.get(name,sum(ord(c) for c in name)%4)
  if variant==0:
   part('Hair short',(.47,.43,.12),(0,-.016,1.855),hr,coll,arm,'Head',.045)
   part('Hair side part',(.23,.085,.10),(.09,.182,1.80),hr,coll,arm,'Head',.025)
  elif variant==1:
   part('Hair swept cap',(.46,.43,.17),(0,-.012,1.87),hr,coll,arm,'Head',.065)
   part('Hair swept lock',(.29,.07,.12),(-.095,.197,1.815),hr,coll,arm,'Head',.033)
  elif variant==2:
   part('Hair neat',(.47,.44,.13),(0,-.025,1.86),hr,coll,arm,'Head',.047)
   part('Hair temple',(.10,.24,.16),(-.18,.025,1.785),hr,coll,arm,'Head',.037)
  else:
   part('Hair rounded',(.48,.44,.19),(0,-.012,1.86),hr,coll,arm,'Head',.07)
   part('Hair curl',(.19,.11,.105),(.10,.194,1.825),hr,coll,arm,'Head',.04)
 for side,sgn in [('L',1),('R',-1)]:
  xx=sgn*.45;lx=sgn*.17
  part('Upperarm '+side,(.26,.32,.30),(xx,0,1.30),top,coll,arm,'Upperarm.'+side,.009)
  part('Lowerarm '+side,(.25,.31,.19),(xx,0,1.055),sk,coll,arm,'Lowerarm.'+side,.008)
  part('Hand '+side,(.24,.30,.16),(xx,0,.88),sk,coll,arm,'Hand.'+side,.01)
  part('Upperleg '+side,(.30,.34,.37),(lx,0,.665),bot,coll,arm,'Upperleg.'+side,.008)
  part('Lowerleg '+side,(.30,.34,.35),(lx,0,.305),bot,coll,arm,'Lowerleg.'+side,.008)
  part('Foot '+side,(.31,.43,.13),(lx,.045,.065),shoe,coll,arm,'Foot.'+side,.01)
 mesh=bpy.data.meshes.new(name+' • flat original face');mesh.from_pydata([(.20,.216,1.435),(-.20,.216,1.435),(-.20,.216,1.84),(.20,.216,1.84)],[],[(0,1,2,3)]);mesh.update();uv=mesh.uv_layers.new()
 for l in mesh.loops:uv.data[l.index].uv=[(0,0),(1,0),(1,1),(0,1)][l.vertex_index]
 face=bpy.data.objects.new('Face • '+name,mesh);coll.objects.link(face);bind(face,arm,'Head');face.data.materials.append(public_face_material('concern' if monster else 'smile'))
 arm.scale=(height/1.92,)*3;arm['public_original_rig']=True
 return arm,face,coll
def set_actor(actor,where,heading,expression='smile',pose=None,visible=True):
 arm,face,col=actor
 for o in col.all_objects:
  if o is not None:o.hide_render=not visible
 arm.location=where;arm.rotation_euler.z=math.radians(heading)
 for n in FK:
  b=arm.pose.bones[n];b.rotation_mode='XYZ';b.rotation_euler=tuple(math.radians(v) for v in (pose or {}).get(n,(0,0,0)))
 m=public_face_material(expression)
 if not face.data.materials or face.data.materials[0]!=m:face.data.materials.clear();face.data.materials.append(m)
