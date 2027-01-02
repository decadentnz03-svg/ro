"""Cycles passes for the noodle stand review only."""
from functools import lru_cache
import json
import math
import os
from pathlib import Path
import random
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index('--')+1:]
assets, cast_root, output = [Path(arg).resolve() for arg in args[:3]]
check_only = '--check-layout' in args[3:]
if not check_only and os.environ.get('GITHUB_ACTIONS') != 'true':
    raise RuntimeError('The preview is rendered on GitHub Actions.')

C = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
assets_data = json.loads((cast_root/'cast.json').read_text())
rng = random.Random(417)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transparent_max_bounces = 4
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.compression = 22
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
scene.render.use_persistent_data=True
scene.world=bpy.data.worlds.new('Courtyard light')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.49,.71,1.,1.)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.47
scene.cycles.samples=int(os.getenv('SAMPLES','9'))
scene.render.resolution_percentage=int(os.getenv('SIZE','100'))
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=1
scene.view_settings.exposure=.32

def point(xyz):
    return C.to_3x3() @ Vector(xyz)

def linear(v):
    return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4

def rgba(hex_color):
    return tuple(linear(int(hex_color[i:i+2],16)/255) for i in (0,2,4))+(1.,)

def light(name, kind, location, target, energy, tint):
    data = bpy.data.lights.new(name, kind)
    lamp = bpy.data.objects.new(name,data)
    scene.collection.objects.link(lamp)
    lamp.location = point(location)
    lamp.rotation_euler = (point(target)-lamp.location).to_track_quat('-Z','Y').to_euler()
    data.energy, data.color = energy, tint
    return data


light('Amber sun','SUN',(7,11,-7),(0,0,0),4.7,(1,.83,.57)).angle=.14
light('Softbox','AREA',(-4,8,6),(0,4,0),540,(1,.88,.74)).size=6
light('Edge','AREA',(4,8,-3),(0,4,0),1040,(1,.8,.45)).size=3.2

@lru_cache(None)
def cast_material(color, atlas, face):
    mat=bpy.data.materials.new(atlas or 'Studio solid')
    mat.use_nodes=True
    graph=mat.node_tree
    shader=graph.nodes.get('Principled BSDF')
    base=tuple(linear(c) for c in color)+(1.,)
    shader.inputs['Roughness'].default_value=.5 if face else .63
    shader.inputs['Base Color'].default_value=base
    if atlas.startswith('glow'):
        shader.inputs['Emission Color'].default_value=base
        shader.inputs['Emission Strength'].default_value=2.4
    elif atlas:
        texture=graph.nodes.new('ShaderNodeTexImage')
        texture.image=bpy.data.images.load(str(cast_root/'textures'/f'{atlas}.png'),check_existing=True)
        texture.extension='EXTEND'
        mix=graph.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=base
        graph.links.new(texture.outputs['Alpha'],mix.inputs[0])
        graph.links.new(texture.outputs['Color'],mix.inputs[2])
        graph.links.new(mix.outputs[0],shader.inputs['Base Color'])
    return mat

@lru_cache(None)
def cast_mesh(key,color,tex,kind):
    vertices, indices = assets_data['meshes'][key]
    vectors=[Vector(v[:3]) for v in vertices]
    normals=[Vector(v[3:6]) for v in vertices]
    triangles=[]
    for i,j,k in indices:
        face=(vectors[j]-vectors[i]).cross(vectors[k]-vectors[i])
        if face.length_squared<1e-16:
            continue
        triangles.append((i,j,k) if face.dot(normals[i]+normals[j]+normals[k])>=0 else (i,k,j))
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(vectors,[],triangles)
    mesh.update()
    mesh.materials.append(cast_material(color,tex,kind==3))
    uvs=mesh.uv_layers.new(name='Studio UV')
    for poly in mesh.polygons:
        poly.use_smooth=True
        for idx in poly.loop_indices:
            u,v=vertices[mesh.loops[idx].vertex_index][6:8]
            uvs.data[idx].uv=(u,1-v+(.065 if key=="head" else 0))
    mesh.normals_split_custom_set_from_vertices([n.normalized() for n in normals])
    return mesh

camera=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Portrait camera'))
scene.collection.objects.link(camera)
scene.camera=camera
camera.data.sensor_fit='HORIZONTAL'
camera.data.clip_end=250
output.mkdir(parents=True,exist_ok=True)
previous=[]
for i, shot in enumerate(assets_data['scenes'],1):
    for obj in previous:
        curve=obj.data if obj.type=='CURVE' else None
        bpy.data.objects.remove(obj,do_unlink=True)
        if curve: bpy.data.curves.remove(curve)
    previous=[]
    for key,transform,color,tex,kind in shot['parts']:
        obj=bpy.data.objects.new(key,cast_mesh(key,tuple(color),tex,kind))
        scene.collection.objects.link(obj)
        obj.matrix_world=C@Matrix(transform)
        previous.append(obj)

    for color,radius,points in shot['curves']:
        curve=bpy.data.curves.new('Noodle','CURVE')
        curve.dimensions='3D'
        curve.bevel_depth=radius
        curve.bevel_resolution=2
        spline=curve.splines.new('POLY')
        spline.points.add(len(points)-1)
        for p,xyz in zip(spline.points,points):
            p.co=(*point(xyz),1)
        curve.materials.append(cast_material(tuple(v/255 for v in bytes.fromhex(color)),'',False))
        ob=bpy.data.objects.new('Strand',curve)
        scene.collection.objects.link(ob)
        previous.append(ob)
    setting=shot['camera']
    camera.location=point(setting['eye'])
    camera.rotation_euler=(point(setting['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=setting['lens']
    name=f"{shot['frame']:04d}.jpg"
    camera.data.dof.use_dof=True
    camera.data.dof.focus_distance=(point(setting['target'])-camera.location).length
    camera.data.dof.aperture_fstop=setting.get('stop',1.6)
    camera.rotation_euler.rotate_axis('Z',math.radians(setting.get('roll',0)))
    scene.render.filepath=str(output/name)
    print(f'Prepared {name}',flush=True)
    if not check_only:
        bpy.ops.render.render(write_still=True)
