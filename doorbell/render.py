"""Render the approved doorbell storyboard as 11 PNG files, in Blender."""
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
scene.world = bpy.data.worlds.new('Photographed partly cloudy sky')
scene.world.use_nodes = True
world = scene.world.node_tree
env = world.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(str(assets/'sky.hdr'))
texture_coordinates = world.nodes.new('ShaderNodeTexCoord')
sky_rotation = world.nodes.new('ShaderNodeVectorRotate')
sky_rotation.rotation_type = 'Z_AXIS'
sky_rotation.inputs['Angle'].default_value = math.radians(34)
world.links.new(texture_coordinates.outputs['Generated'], sky_rotation.inputs['Vector'])
world.links.new(sky_rotation.outputs['Vector'], env.inputs['Vector'])
lighting = world.nodes.get('Background')
lighting.inputs['Strength'].default_value = .48
world.links.new(env.outputs['Color'],lighting.inputs['Color'])
sky_camera = world.nodes.new('ShaderNodeBackground')
sky_camera.inputs['Strength'].default_value = .86
world.links.new(env.outputs['Color'], sky_camera.inputs['Color'])
path = world.nodes.new('ShaderNodeLightPath')
sky_mix = world.nodes.new('ShaderNodeMixShader')
world.links.new(path.outputs['Is Camera Ray'], sky_mix.inputs[0])
world.links.new(lighting.outputs[0], sky_mix.inputs[1])
world.links.new(sky_camera.outputs[0], sky_mix.inputs[2])
world.links.new(sky_mix.outputs[0], world.nodes.get('World Output').inputs[0])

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

light('Afternoon sun', 'SUN',(-14,20,17),(0,0,0),2.1,(1.,.90,.77)).angle=.065
light('Warm hallway fill','AREA',(0,6.10,-6.7),(0,3.2,-4.25),160,(1.,.80,.57)).shape='DISK'

@lru_cache(None)
def material(name, paint='ffffff', texture='', tile=1., bump=.18):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value = rgba(paint)
    node.inputs['Roughness'].default_value = .72
    if texture:
        nodes, links = mat.node_tree.nodes, mat.node_tree.links
        color = nodes.new('ShaderNodeTexImage')
        color.image = bpy.data.images.load(str(assets/f'{texture}.jpg'), check_existing=True)
        uv = nodes.new('ShaderNodeTexCoord')
        mapping = nodes.new('ShaderNodeVectorMath')
        mapping.operation='SCALE'
        mapping.inputs['Scale'].default_value = tile
        links.new(uv.outputs['UV'],mapping.inputs[0])
        links.new(mapping.outputs['Vector'],color.inputs['Vector'])
        tint = nodes.new('ShaderNodeMixRGB')
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        tint.inputs[2].default_value=rgba(paint)
        links.new(color.outputs['Color'],tint.inputs[1])
        links.new(tint.outputs[0],node.inputs['Base Color'])
        normal = nodes.new('ShaderNodeTexImage')
        normal.image = bpy.data.images.load(str(assets/f'{texture}_normal.jpg'), check_existing=True)
        normal.image.colorspace_settings.name='Non-Color'
        links.new(mapping.outputs['Vector'],normal.inputs['Vector'])
        convert = nodes.new('ShaderNodeNormalMap')
        convert.inputs['Strength'].default_value = bump
        links.new(normal.outputs['Color'],convert.inputs['Color'])
        links.new(convert.outputs['Normal'],node.inputs['Normal'])
    return mat

def box(name, xyz, dims, mat, bevel=.02, angle=0., parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    # Apply the dimensions before beveling so miter widths are in world units.
    obj.scale = (dims[0], dims[2], dims[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = point(xyz)
    obj.rotation_euler.z = math.radians(angle)
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new('Edge radius','BEVEL')
        modifier.width = bevel
        modifier.segments = 2
        obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
    if parent is not None:
        obj.parent = parent
    return obj

siding = material('Photographed blue painted siding','f5f7f6','blue_painted_planks',2.4)
oak = material('Oak grain','e8caa3','oak_wood_planks',1.)
roof = material('Slate shingles','a6b2bc','roof_slates_02',3.1)
stone = material('Herringbone pavers','f3f0ed','herringbone_concrete_tile_02',3.6)
road = material('Asphalt','c0c7c7','asphalt_02',6.)
turf = material('Grass photographic base','c9dbad','grass_ground',6.0)
trim = material('Ivory painted trim','e8e8d9')
glass = material('Glazed windows','78a4b7')
glass.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.21
interior = material('Warm hallway plaster','dbc3a0')
depth = material('Recessed threshold','332a24')
metal = material('Brush dark brass','695b3c')
metal.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.55
button_mat = material('Red doorbell button','bb211d')
button_mat.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.26
skin = material('Resident hand','db9e76')
cuff = material('Resident sleeve','e3ddcf')

box('Grass lot', (0,-.22,12), (82,.38,72),turf)
box('Front walk',(0,.005,12.6),(5.85,.065,28.8),stone,.012)
box('Concrete sidewalk',(0,.01,28),(82,.10,3.15),trim,.025)
box('Asphalt street',(0,.005,34.4),(90,.10,9.25),road)
box('Opposite sidewalk',(0,.01,40),(82,.10,1.9),trim)
for x in range(-36,40,7):
    box('Street stripe',(x,.072,34.4),(3.5,.014,.11),trim,0)
box('Porch step',(0,.315,-1.17),(7.3,.60,.96),stone,.035)
box('Porch landing',(0,.59,-2.43),(7.9,.38,2.40),stone,.035)
box('Inside landing',(0,.62,-6.3),(5.2,.30,5.5),oak,.015)

for label,x,width in [('West facing',-5.77,7.14),('East facing',5.77,7.14)]:
    box(label,(x,4.28,-4.05),(width,8.56,.64),siding,.028)
box('Lintel',(0,7.83,-4.05),(4.44,1.46,.64),siding)
box('House side left',(-9.31,4.28,-9.1),(.55,8.56,10.4),siding)
box('House side right',(9.31,4.28,-9.1),(.55,8.56,10.4),siding)
box('Interior rear',(0,4.15,-11.0),(18.7,8.3,.5),interior)
box('Interior left',(-3.77,3.8,-7.14),(.41,7.6,6.0),interior)
box('Interior right',(3.77,3.8,-7.14),(.41,7.6,6.0),interior)
box('Front eave',(0,8.47,-3.7),(19.7,.22,1.25),trim,.034)
box('Covered entry',(0,7.54,-2.6),(8.1,.22,3.0),roof,.034)

def gable(x,z,width,height,deep):
    # Roof profile extruded over the depth of the house.
    left,right=x-width/2,x+width/2
    peak=height+width*.21
    verts=[(left,height,z),(right,height,z),(x,peak,z),
           (left,height,z-deep),(right,height,z-deep),(x,peak,z-deep)]
    mesh=bpy.data.meshes.new('Pitched roof')
    mesh.from_pydata([point(v) for v in verts],[],[(0,2,1),(3,4,5),(0,3,5,2),(2,5,4,1)])
    mesh.update()
    obj=bpy.data.objects.new('Pitched roof',mesh)
    scene.collection.objects.link(obj)
    obj.data.materials.append(roof)
    uv=mesh.uv_layers.new(name='Roof UV')
    for polygon in mesh.polygons:
        for idx in polygon.loop_indices:
            a,b,c=verts[mesh.loops[idx].vertex_index]
            uv.data[idx].uv=((a-left)/width,(z-c)/deep)
    return obj

gable(0,-3.45,20.2,8.55,11.3)
for x in (-6.29,6.15):
    box('Recessed window trim',(x,4.59,-3.64),(2.74,3.07,.15),trim)
    box('Blue window glass',(x,4.63,-3.54),(2.41,2.72,.065),glass)
    box('Window mullion vertical',(x,4.63,-3.48),(.10,2.73,.07),trim,.008)
    box('Window mullion horizontal',(x,4.63,-3.48),(2.42,.10,.07),trim,.008)
    box('Stone sill',(x,3.02,-3.55),(2.99,.17,.55),trim)

for x in (-2.26,2.26):
    box('Door casing',(x,3.86,-3.63),(.26,6.14,.20),trim)
box('Door casing head',(0,6.94,-3.63),(4.82,.26,.20),trim)
hinge = bpy.data.objects.new('Door hinge',None)
scene.collection.objects.link(hinge)
hinge.location = point((-2.06,.79,-3.76))
box('Oak door leaf',(2.06,2.99,0),(4.11,5.97,.22),oak,.06,parent=hinge)
for y in (1.44,4.27):
    box('Door raised panel',(2.06,y,.13),(3.36,2.25,.105),oak,.036,parent=hinge)
box('Door inset window',(2.06,4.60,.194),(2.61,1.27,.045),glass,.025,parent=hinge)
for x in (1.61,2.51):
    box('Door window divider',(x,4.6,.24),(.081,1.27,.06),trim,.009,parent=hinge)
box('Door brass lever',(3.45,2.57,.25),(.64,.12,.23),metal,.051,parent=hinge)

box('Bell backplate',(2.95,4.12,-3.66),(.59,.89,.22),metal,.09)
button = box('Pressable bell',(2.95,4.12,-3.49),(.36,.37,.14),button_mat,.07)
box('Bell indicator rim',(2.95,4.56,-3.52),(.16,.07,.04),trim,.015)
for x,w,z in [(-19,12,46),(-5,10,46),(10,13,47),(26,15,46),(-32,11,48)]:
    walls = material(f'Neighbour house {x}',random.Random(x).choice(('c8b7a0','c2ccd1','bcc9ab')))
    box('Neighbour walls',(x,3.1,z),(w,6.2,6.5),walls,.05)
    gable(x,z+3.4,w+.45,6.22,7.0)
    for pos in (-1,1):
        box('Neighbour window',(x+pos*w*.28,3.73,z-3.31),(1.79,2.1,.20),trim)
        box('Neighbour window pane',(x+pos*w*.28,3.73,z-3.43),(1.50,1.82,.06),glass)
for x in (-32,-28,-24,-20,-16,-12,-8,8,12,16,20,24,28,32):
    box('Oak fence post',(x,1.21,25.8),(.22,2.42,.23),oak,.026)
    if x not in (-8,32):
        for y in (.72,1.65):
            box('Oak fence rail',(x+2,y,25.8),(4.0,.18,.19),oak,.016)

def import_model(name):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(assets/name/f'{name}_1k.gltf'))
    imported=set(bpy.data.objects)-before
    bpy.context.view_layer.update()
    meshes=[obj for obj in imported if obj.type=='MESH']
    bounds=[obj.matrix_world @ Vector(c) for obj in meshes for c in obj.bound_box]
    if not bounds:
        raise ValueError('Empty downloaded model '+name)
    lower=Vector(tuple(min(v[i] for v in bounds) for i in range(3)))
    upper=Vector(tuple(max(v[i] for v in bounds) for i in range(3)))
    center=(lower+upper)*.5
    center.z=lower.z
    # Merge each downloaded model once. Instances share the combined mesh.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    if len(meshes)>1:
        bpy.ops.object.join()
    merged=bpy.context.view_layer.objects.active
    instances=[(merged.data, Matrix.Translation(-center)@merged.matrix_world)]
    for obj in list(set(bpy.data.objects)-before):
        bpy.data.objects.remove(obj,do_unlink=True)
    return instances,upper-lower

def instantiate(name, library, xyz, height, heading=0):
    parts, size = library
    scale=height/size.z
    place=Matrix.Translation(point(xyz))@Matrix.Rotation(heading,4,'Z')@Matrix.Scale(scale,4)
    for part,transform in parts:
        obj=bpy.data.objects.new(name,part)
        scene.collection.objects.link(obj)
        obj.matrix_world=place@transform
        yield obj

grass = import_model('grass_bermuda_01')
shrub = import_model('shrub_01')
parcel_model = import_model('cardboard_box_01')
for _ in range(740):
    x=rng.uniform(-14,14)
    z=rng.uniform(-1.0,24.9)
    if abs(x)<3.03 or (x<-3 and 5.5<z<7.8):
        continue
    # Short maintained turf reads as individual blades in the lower foreground.
    list(instantiate('Bermuda grass',grass,(x,-.016,z),rng.uniform(.105,.27),rng.uniform(0,math.tau)))
for x,z,height in [(-6.1,3.90,3.10),(-8.2,5.1,3.45),(-9.8,9.35,2.95),(9.8,1.8,3.35),
                   (11.5,6.7,3.35),(-14,19,3.65),(15,21.5,3.85),(-21,40.1,4.60),(17,41,3.80)]:
    list(instantiate('Shrub',shrub,(x,.035,z),height,rng.uniform(0,math.tau)))

@lru_cache(None)
def cast_material(color, atlas, face):
    mat=bpy.data.materials.new(atlas or 'Studio solid')
    mat.use_nodes=True
    graph=mat.node_tree
    shader=graph.nodes.get('Principled BSDF')
    base=tuple(linear(c) for c in color)+(1.,)
    shader.inputs['Roughness'].default_value=.5 if face else .63
    shader.inputs['Base Color'].default_value=base
    if atlas:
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
            uvs.data[idx].uv=(u,1-v)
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
        bpy.data.objects.remove(obj,do_unlink=True)
    previous=[]
    hinge.rotation_euler.z=math.radians(shot['door'])
    button.location.y=3.49+.045*shot['button']
    for key,transform,color,tex,kind in shot['parts']:
        obj=bpy.data.objects.new(key,cast_mesh(key,tuple(color),tex,kind))
        scene.collection.objects.link(obj)
        obj.matrix_world=C@Matrix(transform)
        previous.append(obj)
    if shot['parcel'] is not None:
        x,y,z=shot['parcel']
        previous.extend(instantiate('Parcel',parcel_model,(x,y-.33,z),.69,.18))
    if shot['resident_arm']:
        px,py,pz=shot['parcel']
        previous.append(box('Sleeve from inside',(px-.42,py+.11,pz-.74),(.57,.56,1.47),cuff,.07))
        previous.append(box('Hand receiving parcel',(px-.42,py+.04,pz+.015),(.46,.40,.43),skin,.08))
    setting=shot['camera']
    camera.location=point(setting['eye'])
    camera.rotation_euler=(point(setting['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=setting['lens']
    name=f"{i:02d}_{shot['frame']:04d}_{shot['name']}.png"
    scene.render.filepath=str(output/name)
    print(f'Prepared {name}',flush=True)
    if not check_only:
        bpy.ops.render.render(write_still=True)
