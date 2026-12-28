"""Correctif technique de 4 inserts: la craie est attachée à la vraie main du rig accroupi."""
import sys,math,bpy
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent;P=D.parent/'production_cut';sys.path[:0]=[str(D),str(P)]
import picture
from scene_parts import block
from common import ground
ORIGINAL=picture.setup
AFFECTED=(1,11,14,32)
def V(a):return Vector(a)
def bone_matrix(b,h,t):
 # Map the physical head/tail of each original shared FK bone onto contiguous joints.
 b0=b.bone;orig=b0.tail_local-b0.head_local;dv=t-h;angle=orig.rotation_difference(dv)
 return Matrix.Translation(h)@angle.to_matrix().to_4x4()@b0.matrix_local.to_3x3().to_4x4()@Matrix.Diagonal((1,dv.length/orig.length,1,1))
def joint(h,t,pole):
 d=t-h;u=d.normalized();n=pole-u*pole.dot(u)
 if n.length<.01:n=V((0,1,0))-u*u.y
 reach=d.length;length=max(.266,reach*.518)
 return (h+t)*.5+n.normalized()*min(.23,max(0,length*length-(reach*.5)**2)**.5)
def setup(i,draft):
 sc,row,q=ORIGINAL(i,draft)
 if i not in AFFECTED:return sc,row,q
 a=row['frame_in'];b=row['frame_out'];actor=next(o for o in sc.objects if o.type=='ARMATURE' and row['actor'] in o.name)
 # Never leave a second hand nor its shadow in scene; old floating insert and stale chalk-on-hand are removed.
 for o in list(sc.objects):
  if (o.parent and o.parent.name.startswith('Cụm bàn tay cận phấn')) or (o.parent==actor and (' phấn white' in o.name or ' phấn gray' in o.name)):bpy.data.objects.remove(o,do_unlink=True)
 anchor=next((o for o in sc.objects if o.name.startswith('Cụm bàn tay cận phấn')),None)
 if anchor:bpy.data.objects.remove(anchor,do_unlink=True)
 gray=i!=1
 for o in list(sc.objects):
  if o.name.startswith('Vệt phấn xám' if gray else 'Vệt phấn trắng'):bpy.data.objects.remove(o,do_unlink=True)
 p0=V((-.055,.245,.012)) if gray else V((-.265,.375,.012));p1=V((.185,.755,.012)) if gray else V((.288,.464,.012))
 dist=(p1-p0).length;stroke=block('Nét phấn thật dưới đầu viên',(dist,.042,.010),p0,'#778492' if gray else '#f7f5dd',.003);stroke.rotation_euler.z=math.atan2(p1.y-p0.y,p1.x-p0.x)
 actor.animation_data_clear();actor.location=(-.48,.67,ground(-.48,.67,3,'Sàn')+.001);actor.scale=(1,1,1);actor.rotation_mode='XYZ';actor.rotation_euler=(0,0,math.radians(160))
 for pb in actor.pose.bones:
  pb.rotation_mode='QUATERNION';pb.bone.inherit_scale='NONE';pb.matrix_basis=Matrix.Identity(4)
 bpy.context.view_layer.update();inv=actor.matrix_world.inverted();yawn=actor.matrix_world.to_3x3()
 def setbone(n,h,t,f):
  pb=actor.pose.bones[n];goal=bone_matrix(pb,h,t);pb.matrix=goal
  for key in ('location','rotation_quaternion','scale'):pb.keyframe_insert(key,frame=f,group=n)
  return goal.copy()
 def fromroot(n,mroot):
  return mroot@actor.data.bones['Root'].matrix_local.inverted()@actor.data.bones[n].head_local
 # Discrete poses of the actual root and 13 named FK joints. Shoes/knee remain on the sidewalk.
 fs=sorted({a,b,*[round(a+(b-a)*v) for v in (.17,.35,.52,.70,.81,.92)]});lifts={}
 for f in fs:
  sc.frame_set(f);u=(f-a)/(b-a);k=min(1.,u/.70);t=k*k*(3-2*k);raise_z=.082*max(0.,(u-.72)/.28)
  tw=p0.lerp(p1,t);tw.z+=raise_z;lifts[f]=raise_z;wanted=inv@tw
  root_head=V((0,-.115,.315));root_end=V((-.025*t,.235+.06*t,.668-.026*t));rm=setbone('Root',root_head,root_end,f);bpy.context.view_layer.update()
  neck=fromroot('Head',rm);setbone('Head',neck,neck+V((.024,.125,.360)),f)
  loc={}
  for side,sg in [('L',1),('R',-1)]:
   x=.185*sg;hip=fromroot('Upperleg.'+side,rm);knee=V((x,.13,.168)) if side=='R' else V((x,.265,.378));ankle=V((x,-.215,.153)) if side=='R' else V((x,.385,.153))
   setbone('Upperleg.'+side,hip,knee,f);bpy.context.view_layer.update();setbone('Lowerleg.'+side,knee,ankle,f);bpy.context.view_layer.update();setbone('Foot.'+side,ankle,ankle+V((0,.12,-.075)),f)
   shoulder=fromroot('Upperarm.'+side,rm)
   # Wrist target has a physical palm and 13cm chalk below, rather than an orphaned floating sleeve.
   wrist=wanted+V((0,-.036,.235)) if side=='R' else V((.24,.29,.47));ht=wanted+V((0,.012,.105)) if side=='R' else V((.22,.31,.365))
   elbow=joint(shoulder,wrist,V((-.49 if side=='R' else .49,-.20,.04)));setbone('Upperarm.'+side,shoulder,elbow,f);bpy.context.view_layer.update();setbone('Lowerarm.'+side,elbow,wrist,f);bpy.context.view_layer.update();setbone('Hand.'+side,wrist,ht,f);bpy.context.view_layer.update()
  stroke.location=(p0+p0.lerp(p1,t))*.5;stroke.location.z=p0.z;stroke.scale=(max(.006,t),1,1)
  for key in ('location','scale'):stroke.keyframe_insert(key,frame=f)
 # Link chalk to the canonical Hand.R, preserving its physical initial world transform.
 sc.frame_set(a);bpy.context.view_layer.update();tool=block('Craie tenue • vraie main R',(.041,.046,.165),(p0.x,p0.y,p0.z+.0825),'#7b8389' if gray else '#faf2dc',.006);bpy.context.view_layer.update()
 W=tool.matrix_world.copy();tool.parent=actor;tool.parent_type='BONE';tool.parent_bone='Hand.R';bpy.context.view_layer.update();tool.matrix_world=W;bpy.context.view_layer.update()
 audits=[]
 for f in fs:
  sc.frame_set(f);bpy.context.view_layer.update();palm=actor.matrix_world@actor.pose.bones['Hand.R'].tail;tip=tool.matrix_world@V((0,0,-.0825));pt=stroke.matrix_world@V((dist*.5,0,0));errors=[]
  for part in ('L','R'):
   for p,c in [('Upperarm','Lowerarm'),('Lowerarm','Hand'),('Upperleg','Lowerleg'),('Lowerleg','Foot')]:
    errors.append((actor.pose.bones[p+'.'+part].tail-actor.pose.bones[c+'.'+part].head).length)
  report=[f,round((tip.xy-pt.xy).length,4),round(tip.z-p0.z-lifts[f],4),round((palm-tool.matrix_world.translation).length,4),round(max(errors),4)]
  assert report[1]<.035 and abs(report[2])<.025 and report[3]<.115 and report[4]<.015,(i,report)
  audits.append(report)
 # Validate the actual full chain in every native frame, including shoulder and neck links to the bent torso.
 root_contract=actor.data.bones['Root'].matrix_local.inverted();frame_attach=[]
 for f in range(a,b+1):
  sc.frame_set(f);bpy.context.view_layer.update();rootpose=actor.pose.bones['Root'].matrix.copy()
  errs={name:round((actor.pose.bones[name].head-(rootpose@root_contract@actor.data.bones[name].head_local)).length,5) for name in ('Head','Upperarm.R','Upperarm.L','Upperleg.R','Upperleg.L')}
  assert max(errs.values())<.035,(i,f,errs)
  frame_attach.append([f,max(errs.values())])
 q['pose_head_shoulder_seat_every_frame']=frame_attach;q['bodylink_verified']=True
 q.update(handfix='actual shared 13-FK kneeling actor, prop bone-parented Hand.R, shoulders/elbows/wrists contiguous',hand_checks='frame, chalk/stroke XY m, signed height error m, palm/chalk distance m, max chain gap m',hand_samples=audits)
 sc.frame_set(a);return sc,row,q
picture.setup=setup
if __name__=='__main__':picture.main()
