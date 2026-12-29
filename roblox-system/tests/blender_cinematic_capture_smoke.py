"""Small actual Blender evaluated-scene test, NO episode/story-frame render."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'06_qa'/'cinematic'));sys.path.insert(0,str(root/'tests'))
from cinematic_fixture import fixture
from capture import Collector,world_layout
m,w,t=fixture();bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=25
def cube(name,co,size):
 bpy.ops.mesh.primitive_cube_add(size=1,location=co);o=bpy.context.object;o.name=name;o.scale=size;return o
def empty(name,co):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.location=co;return o
p=m['places'][0];s['cinematic_place']=p['id']
ground=cube(p['ground_objects'][0],(0,0,-.25),(100,100,.5))
for i,x in enumerate(p['layout']):
 o=cube(x['object'],(-13+i*3,-5,2+i),(2.0,2.0,4.0));o['asset_key']=x['asset_key']
for i,z in enumerate(p['zones']):empty(z['anchor_object'],(i*10,0,0))
for i,e in enumerate(m['entities']):
 rootobj=empty(e['root_object'],(i*2,0,0));body=cube(e['projection_object'],(0,0,2.4),(1.4,1,3.2));body.parent=rootobj;body.location=(0,0,2.4)
 if e['kind']=='actor':
  head=cube(e['head_object'],(0,0,4.4),(1.1,1.1,1.1));head.parent=rootobj;head.location=(0,0,4.4)
  pose=empty(e['pose_object'],(0,0,0));pose.parent=rootobj
  face=cube(e['face_object'],(0,-.56,4.4),(.75,.02,.65));face.parent=rootobj;face.location=(0,-.56,4.4)
data=bpy.data.cameras.new('actual-camera');cam=bpy.data.objects.new('actual-camera',data);s.collection.objects.link(cam);cam.location=(2,-12,8);cam.rotation_euler=(Vector((1,0,4))-cam.location).to_track_quat('-Z','Y').to_euler();data.sensor_fit='VERTICAL';data.sensor_height=36;data.lens=30;s.camera=cam
c=Collector(m,'test-actual-blender');s.frame_set(1);c.capture(s,1);a=c.samples[0]
assert abs(a['camera']['height']-8)<.05,a
assert 55<a['camera']['fov']<70,a
assert a['camera_collision'] is False and a['camera_collision_detail']['method']=='evaluated-volume-frustum-v2' and a['camera_collision_detail']['context_required'] is True
assert a['entities']['actor-one']['active'] and a['entities']['actor-one']['head_visible'],a['entities']['actor-one']
assert len(a['visible_layout'])>=1 and len(a['context'])==len(p['layout'])
rootobj=bpy.data.objects['actor-one-root'];old=rootobj.as_pointer();rootobj.location.x+=.7;s.frame_set(2);c.capture(s,2);b=c.samples[1]
assert b['entities']['actor-one']['instance']==a['entities']['actor-one']['instance']==str(old)
assert abs(b['entities']['actor-one']['pos'][0]-a['entities']['actor-one']['pos'][0]-.7)<.0001
assert b['entities']['actor-one']['head_bbox']!=a['entities']['actor-one']['head_bbox']
wl=world_layout(p,bpy.context.evaluated_depsgraph_get());assert len(wl['objects'])==len(p['layout']) and len(wl['zone_positions'])==2
print('BLENDER_ACTUAL_CAPTURE_SMOKE_PASS',bpy.app.version_string,'height',a['camera']['height'],'FOV',a['camera']['fov'],'head_bbox',a['entities']['actor-one']['head_bbox'],'persistent instance moved',flush=True)
