"""Unsaved neutral asset-only diagnostic view; no narrative scene/camera production."""
import bpy as b,math,json,hashlib
from pathlib import Path
from mathutils import Vector as V
P=Path(__file__).resolve().parents[1];O=P/'preflight/props';S=b.context.scene
clip=b.data.objects['P-CLIPPER'];gum=b.data.objects['P-GUM'];tail=b.data.objects['P-GUM separate tapered strand'];blob=b.data.objects['P-GUM blob only']
assert len([o for o in clip.children if o.name.startswith('Clipper silver tooth')])==8 and tail.type=='CURVE' and blob.parent==gum and tail.parent==gum
camd=b.data.cameras.new('Asset-only inspection');camd.type='ORTHO';camd.ortho_scale=5.6;cam=b.data.objects.new('Asset-only inspection',camd);S.collection.objects.link(cam);cam.location=(.3,-7,3.0);cam.rotation_euler=(V((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
world=b.data.worlds.new('Asset-only neutral background');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.17,.21,1);world.node_tree.nodes['Background'].inputs[1].default_value=.65;S.world=world
d=b.data.lights.new('Asset-only soft key','AREA');d.energy=450;d.shape='DISK';d.size=5;o=b.data.objects.new('Asset-only soft key',d);S.collection.objects.link(o);o.location=(-2,-4,5);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
d=b.data.lights.new('Asset-only fill','AREA');d.energy=250;d.size=4;o=b.data.objects.new('Asset-only fill',d);S.collection.objects.link(o);o.location=(3,-2,4);o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.use_shadows=True;S.eevee.taa_render_samples=12;S.render.resolution_x=1200;S.render.resolution_y=720;S.render.resolution_percentage=100;S.view_settings.view_transform='Standard';S.view_settings.exposure=0
r=[]
for i,release in enumerate([False,True]):
 tail.hide_render=release
 if release:cam.location=(-1.7,-5.5,3.8);cam.rotation_euler=(V((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
 S.render.filepath=str(O/('actual-props-release.png' if release else 'actual-props-tether.png'));b.ops.render.render(write_still=True)
 p=Path(S.render.filepath);r.append({'actual':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'independent_tail_hidden':release})
(O/'prop-witness-reopen.json').write_text(json.dumps({'native_model_sha256':hashlib.sha256((O/'scene01-special-props.blend').read_bytes()).hexdigest(),'native_asset_only':True,'actual_mesh_and_curve_verified':True,'views':r},indent=2))
