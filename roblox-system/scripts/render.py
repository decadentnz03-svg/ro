import argparse, json, math, pathlib, sys
import bpy, bmesh
from mathutils import Vector, Matrix
P=pathlib.Path;ROOT=P(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('scene',type=P);ap.add_argument('camera');ap.add_argument('frame',type=int);ap.add_argument('--draft',action='store_true');ap.add_argument('--cast',action='store_true');ap.add_argument('--save-scene',action='store_true')
ap.add_argument('--sequence',action='store_true');ap.add_argument('--until',type=int,default=0)
a=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.sequence and not a.draft:raise RuntimeError('CINEMATIC_GATE_REQUIRED: use approved same-adapter native entrypoint for full sequence, not legacy prototype.')
D=json.loads(a.scene.read_text(encoding='utf8'));bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def color(h):
 def lin(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(lin(int(h[i:i+2],16)/255) for i in (1,3,5))+(1,)
def material(name,hex):
 m=bpy.data.materials.new(name);m.diffuse_color=color(hex);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(hex);p.inputs['Roughness'].default_value=.75
 if name in ('glass','metal','water','rail'):
  p.inputs['Roughness'].default_value=.27;p.inputs['Metallic'].default_value=.32
 return m
M={k:material(k,v) for k,v in D['materials'].items()};meshes={};groups={}
def col(k):
 if k not in groups:groups[k]=bpy.data.collections.new(k);s.collection.children.link(groups[k])
 return groups[k]
def geom(shape,m):
 key=shape,m
 if key in meshes:return meshes[key]
 b=bmesh.new()
 if shape=='box':bmesh.ops.create_cube(b,size=1)
 elif shape=='cyl':bmesh.ops.create_cone(b,segments=24,radius1=.5,radius2=.5,depth=1,cap_ends=True)
 else:bmesh.ops.create_icosphere(b,subdivisions=2,radius=.5)
 g=bpy.data.meshes.new(shape+'.'+m);b.to_mesh(g);b.free();g.materials.append(M[m]);meshes[key]=g;return g
def obj(n,data,group):o=bpy.data.objects.new(n,data);col(group).objects.link(o);return o
for q in D['pieces']:
 o=obj(q['n'],geom(q['shape'],q['mat']),q.get('group','Décor'));o.location=q['p'];o.scale=q['s'];o.rotation_euler=tuple(map(math.radians,q.get('rot',(0,0,0))))
fonts=['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'];font=next((bpy.data.fonts.load(f) for f in fonts if P(f).is_file()),None)
for t in D.get('labels',[]):
 f=bpy.data.curves.new(t['text'],'FONT');f.body=t['text'];f.align_x='CENTER';f.align_y='CENTER';f.size=t['size'];f.extrude=.003
 if font:f.font=font
 o=obj(t['text'],f,'Biển chữ');o.location=t['p'];o.rotation_euler=(math.pi/2,0,0);f.materials.append(M[t['mat']])
for k,xyz in D['anchors'].items():o=obj('Anchor_'+k,None,'Mốc quay');o.empty_display_type='PLAIN_AXES';o.empty_display_size=.25;o.location=xyz
def addcast(cast):
 rigpath=next((ROOT/'local/import/rigs').rglob('Starter_Blocky_Rig.blend'),None);face=next((ROOT/'local/import/faces').rglob(cast['face']),None)
 if not rigpath or not face:raise RuntimeError('Thiếu asset. Chạy python studio.py import <thư mục 4 ZIP> trước.')
 with bpy.data.libraries.load(str(rigpath)) as (src,dst):dst.collections=['Starter Blocky Rig']
 cc=dst.collections[0];s.collection.children.link(cc);arm=next(o for o in cc.all_objects if o.type=='ARMATURE');arm.name=cast['name']+'_Armature';arm.scale=(.39,)*3;arm.location=cast['p'];arm.rotation_euler.z=math.radians(cast.get('heading',180))
 skin=material('Da nhân vật','#d99865');top=material('Áo '+cast['name'],cast['color']);pants=material('Quần','#25384e')
 for o in cc.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  o.data.materials.clear();o.data.materials.append(pants if 'Leg' in o.name else top if o.name.startswith('Torso') else skin)
 for pb in arm.pose.bones:
  if 'IK/FK Switch' in pb:pb['IK/FK Switch']=0
 for f,angle in [(1,0),(36,14),(50,-22),(72,0)]:
  pb=arm.pose.bones['Head'];pb.rotation_mode='XYZ';pb.rotation_euler[1]=math.radians(angle);pb.keyframe_insert('rotation_euler',frame=f)
 bpy.context.view_layer.update()
 # Mặt +Y của rig để nguyên. Tấm UV mang alpha PNG, bám xương đầu.
 face_mesh=bpy.data.meshes.new('Mặt UV');face_mesh.from_pydata([(.51,.602,3.93),(-.51,.602,3.93),(-.51,.602,4.95),(.51,.602,4.95)],[],[(0,1,2,3)]);face_mesh.update();uv=face_mesh.uv_layers.new()
 for loop in face_mesh.loops:uv.data[loop.index].uv=[(0,0),(1,0),(1,1),(0,1)][loop.vertex_index]
 fo=obj('Mặt HD • '+cast['name'],face_mesh,'Nhân vật');fo.parent=arm;mod=fo.modifiers.new('Bám đầu','ARMATURE');mod.object=arm;vg=fo.vertex_groups.new(name='Head');vg.add(list(range(4)),1,'REPLACE')
 fm=material('Biểu cảm '+cast['face'],'#ffffff');tex=fm.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(face));node=fm.node_tree.nodes.get('Principled BSDF');fm.node_tree.links.new(tex.outputs['Color'],node.inputs['Base Color']);fm.node_tree.links.new(tex.outputs['Alpha'],node.inputs['Alpha']);face_mesh.materials.append(fm)
if a.cast:
 for c in D.get('cast',[]):addcast(c)
s.frame_start=1;s.frame_end=72;s.render.fps=24;s.frame_set(a.frame)
for k,c in D['cameras'].items():
 cam=bpy.data.cameras.new(k);co=obj('Camera • '+k,cam,'Máy quay');co.location=c['loc'];co.rotation_euler=(Vector(c['look'])-co.location).to_track_quat('-Z','Y').to_euler();cam.lens=c['lens'];cam.clip_end=1000
 if a.camera==k:s.camera=co
sun=bpy.data.lights.new('Nắng sớm','SUN');sun.energy=D['lights']['power'];sun.color=(1,.82,.63);sun.angle=math.radians(4);so=obj('Nắng sớm',sun,'Ánh sáng');so.rotation_euler=tuple(map(math.radians,D['lights']['sun']))
w=bpy.data.worlds.new('Sáng ven sông');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.57,.68,.83,1);bg.inputs[1].default_value=.65
s.render.engine='CYCLES';s.cycles.samples=8 if a.draft else 88;s.cycles.use_denoising=False;s.cycles.max_bounces=4
s.render.resolution_x,s.render.resolution_y=D['cameras'][a.camera]['res'];s.render.resolution_percentage=60 if a.draft else 100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
out=ROOT/'output';out.mkdir(exist_ok=True);fname=f"{D['id']}-{a.camera}-f{a.frame:03d}"+('-nhap' if a.draft else '')
if a.save_scene:
 s.render.filepath='//frames/SH01_'
 # Đường dẫn vật liệu ngoài tương đối; đóng gói font dùng cho chữ tiếng Việt.
 if font:font.pack()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(fname+'.blend')),compress=True)
if a.sequence:
 import csv
 shots=list(csv.DictReader((ROOT/'configs/shotlist.csv').open(encoding='utf8')))
 edits=D.get('edit') or {}
 cams={k:bpy.data.objects.get('Camera • '+k) for k in D['cameras']}
 for shot in shots:
  target=edits.get(shot['shot'],a.camera);marker=s.timeline_markers.new(shot['shot']+' '+shot['action_vi'],frame=int(shot['frame_in']));marker.camera=cams[target]
 s.render.resolution_x,s.render.resolution_y=1080,1920;s.render.resolution_percentage=25 if a.draft else 100
 # Les marqueurs évaluent la caméra à chaque frame; chaque coupe est reproductible.
 last=int(shots[-1]['frame_out']);s.frame_start=max(1,a.frame);s.frame_end=min(last,a.until or last)
 if s.frame_end<s.frame_start:raise ValueError('Khoảng thời gian rỗng.')
 s.frame_set(s.frame_start);seq=out/(D['id']+'-sequence');seq.mkdir(exist_ok=True);s.render.filepath=str(seq/'f_')
 bpy.ops.render.render(animation=True);print('SEQUENCE:',seq)
else:
 s.render.filepath=str(out/(fname+'.png'));bpy.ops.render.render(write_still=True);print('IMAGE:',s.render.filepath)

