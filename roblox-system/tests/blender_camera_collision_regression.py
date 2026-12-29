"""Synthetic physical regression only. Reproduce measured Bến Mai P03 pose/scale,
not its copyrighted/reference geometry; no episode renders or asset reuse."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'06_qa'/'cinematic'))
from collision import collision_report
STUD=.37
def reset(eye,forward,fov=70):
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
 s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25
 data=bpy.data.cameras.new('collision QA camera');cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam)
 cam.location=eye;cam.rotation_euler=Vector(forward).to_track_quat('-Z','Y').to_euler()
 data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=18/math.tan(math.radians(fov/2));s.camera=cam
 return s,cam
def mesh(name,v,f):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def report(s,cam,context=True):
 bpy.context.view_layer.update();return collision_report(s,bpy.context.evaluated_depsgraph_get(),cam.matrix_world.translation,STUD,cam,context)
def old_ray(s,cam,limit):
 deps=bpy.context.evaluated_depsgraph_get();fw=(cam.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
 return s.ray_cast(deps,cam.location,fw,distance=limit)[0]
def old_six(s,cam):
 deps=bpy.context.evaluated_depsgraph_get()
 return any(s.ray_cast(deps,cam.location,Vector(d),distance=1.2*STUD)[0] for d in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)])
def cube_data(half):
 x=half;v=[(-x,-x,-x),(x,-x,-x),(x,x,-x),(-x,x,-x),(-x,-x,x),(x,-x,x),(x,x,x),(-x,x,x)]
 return v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def plane_in_front(cam,depth,size=2,loose=None):
 eye=cam.location.copy();rot=cam.rotation_euler.to_quaternion();fw=rot@Vector((0,0,-1));right=rot@Vector((1,0,0));up=rot@Vector((0,1,0));c=eye+fw*depth
 verts=[c-right*size-up*size,c+right*size-up*size,c+right*size+up*size,c-right*size+up*size]
 if loose:verts.extend(Vector(x) for x in loose)
 return mesh('open facade synthetic',verts,[(0,1,2,3)])
# Exact real P03 camera pose, scale, measured median center-ray depth. No actual
# protected building model used. Partial facade bbox simulates source import extents.
eye=(-18.96333885,28.5,8.05155373);fw=(.52304244,-.83840454,-.15331155)
s,c=reset(eye,fw);p=plane_in_front(c,.72258,1.5,[(-28.39,8.62,5.76),(-18.61,29.58,11.26)])
bpy.context.view_layer.update()
assert not old_ray(s,c,.3),'old center ray unexpectedly caught P03';assert not old_six(s,c),'old 1.2stud six rays unexpectedly caught P03'
r=report(s,c);assert r['blocked'] and r['reason']=='near_frustum_obstruction' and r['screen_fraction']>=.88,r
print('BEN_MAI_P03_ACTUAL_POSE_REGRESSION',r,flush=True)
assert not report(s,c,False)['blocked'],'safe intentional insert may opt out of near-context test only'
# Deep in a closed cube far beyond sphere clearance: old rays are false negative.
s,c=reset((0,0,0),(0,1,0));v,f=cube_data(5);cube=mesh('solid closed hull',v,f)
bpy.context.view_layer.update();assert not old_six(s,c)
r=report(s,c,False);assert r['blocked'] and r['reason']=='inside_watertight_solid',r
print('DEEP_INSIDE_SOLID_PASS',r,flush=True)
# UV-seam-split vertices physically coincide; topology welding detects occupancy.
s,c=reset((0,0,0),(0,1,0));vv=[];ff=[]
for face in f:
 ff.append(tuple(range(len(vv),len(vv)+len(face))));vv.extend(v[i] for i in face)
o=mesh('split UV seam solid',vv,ff);o.scale=(1.1,.8,1.4);o.rotation_euler.z=.36
r=report(s,c,False);assert r['blocked'] and r['reason']=='inside_watertight_solid',r
print('WELDED_NONUNIFORM_SOLID_PASS',r,flush=True)
# Legitimate open-facing room: bounding box contains camera, actual sphere/rays clear.
s,c=reset((0,0,0),(0,-1,0));v,f=cube_data(4);mesh('open room five walls',v,[q for i,q in enumerate(f) if i!=2])
r=report(s,c);assert not r['blocked'],r
print('VALID_OPEN_INTERIOR_PASS',r,flush=True)
# Legitimate sealed hollow room with inward cavity shell; near wall but safe,
# looking along wall. Opposite nested winding cancels inside void.
s,c=reset((3.35,0,0),(0,1,0));v,f=cube_data(5);vi,fi=cube_data(4);n=len(v)
mesh('closed hollow shell',v+vi,f+[tuple(n+k for k in reversed(q)) for q in fi])
r=report(s,c);assert not r['blocked'],r
print('VALID_HOLLOW_NEAR_WALL_PASS',r,flush=True)
# Legitimate outward-sided room with an offset doorway: rays in finite
# axis/diagonal directions may all exit via backfaces while missing the
# architectural opening. Evaluated large boundary aperture keeps it a room.
s,c=reset((0,0,0),(0,1,0));v,f=cube_data(4);vf=list(v);ff=[q for i,q in enumerate(f) if i!=2]
# Front wall y=-4 with asymmetric doorway x=2..3,z=-3.5..-1.5.
for xa,xb,za,zb in [(-4,2,-4,4),(3,4,-4,4),(2,3,-4,-3.5),(2,3,-1.5,4)]:
 n=len(vf);vf.extend([(xa,-4,za),(xb,-4,za),(xb,-4,zb),(xa,-4,zb)]);ff.append((n,n+1,n+2,n+3))
mesh('open room with actual offset doorway',vf,ff)
r=report(s,c);assert not r['blocked'],r
print('VALID_OFFSET_DOORROOM_PASS',r,flush=True)
# Actual near diagonal surface 0.42m < 1.2stud; axes can miss a small prop.
s,c=reset((0,0,0),(0,1,0));center=Vector((.30,.30,0));u=Vector((1,-1,0)).normalized()*.07;z=Vector((0,0,.07))
mesh('diagonal nearby prop',[center-u-z,center+u-z,center+u+z,center-u+z],[(0,1,2,3)])
bpy.context.view_layer.update();assert not old_six(s,c)
r=report(s,c,False);assert r['blocked'] and r['reason']=='mesh_sphere_clearance',r
print('DIAGONAL_CLEARANCE_PASS',r,flush=True)
# Close to wall looking away, outside physical radius: safe.
s,c=reset((0,0,0),(0,1,0));mesh('safe nearby side wall',[(-2,-.70,-2),(2,-.70,-2),(2,-.70,2),(-2,-.70,2)],[(0,1,2,3)])
r=report(s,c);assert not r['blocked'],r
print('VALID_NEAR_WALL_LOOKING_AWAY_PASS',r,flush=True)
# Hidden render geometry must not count.
s,c=reset((0,0,0),(0,1,0));v,f=cube_data(5);o=mesh('hidden source solid',v,f);o.hide_render=True
r=report(s,c);assert not r['blocked'],r
print('HIDDEN_SOURCE_PASS',r,flush=True)
print('BLENDER_COLLISION_REGRESSION_PASS 9 physical/frustum cases + intentional insert',bpy.app.version_string,flush=True)
