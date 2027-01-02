"""E source-local physical lighting only after actual D colour measurement.
No camera, pose, rig, props, material geometry or canonical T1 editing; no post grade.
"""
from pathlib import Path
import bpy as b, json,hashlib,shutil
R=Path(__file__).resolve().parents[1];P=R/'episode/SCENE01-recovery'
S=next(s for s in b.data.scenes if s.name.startswith('FIRSTWORD | SCENE01 recovery'));b.context.window.scene=S
assert S.name.endswith(' D');S.name='FIRSTWORD | SCENE01 recovery E'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))
def colors():
 return {o.name:{'type':o.data.type,'energy':o.data.energy,'color':list(o.data.color),'use_shadow':bool(o.data.use_shadow)} for o in S.objects if o.type=='LIGHT'}
before=colors()
# Physical world environment uses neutral ambient illumination, still actual source-blue sky for camera rays.
# Avoid blue illumination that made D sage wall/concrete and skin shadows teal.
world=S.world;nt=world.node_tree;nt.nodes.clear()
bo=nt.nodes.new('ShaderNodeOutputWorld')
cam=nt.nodes.new('ShaderNodeBackground');cam.name='Source blue camera sky';cam.inputs['Color'].default_value=(*rgb('58b7e2'),1);cam.inputs['Strength'].default_value=.90
neutral=nt.nodes.new('ShaderNodeBackground');neutral.name='Neutral natural ambient illumination';neutral.inputs['Color'].default_value=(*rgb('dce4e8'),1);neutral.inputs['Strength'].default_value=.62
lp=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(neutral.outputs[0],mix.inputs[1]);nt.links.new(cam.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bo.inputs['Surface'])
# Physical face and facade bounces neutral-warm, unchanged true sun direction, real shadow support.
face=b.data.objects['FW source open sky face fill'].data;face.color=rgb('fff8ef');face.energy=380
wall=b.data.objects['FW source localized facade bounce'].data;wall.color=rgb('fff8ef');wall.energy=64
assert S.eevee.use_shadows and all(o.data.use_shadow for o in S.objects if o.type=='LIGHT')
for n in ('map-preservation','camera-solve','native-prop-track','native-misc-track'):shutil.copy2(P/f'scene-D-{n}.json',P/f'scene-E-{n}.json')
record=json.load(open(P/'scene-D-build-record.json'));record['actual_scene_name']=S.name;record['lighting_only_fix']='scene-E-physical-light-fix.json';record['source_native_D_sha256']=sha(P/'FIRSTWORD-SCENE01-native-D.blend')
(P/'scene-E-build-record.json').write_text(json.dumps(record,indent=2))
(P/'scene-E-physical-light-fix.json').write_text(json.dumps({'D_native_sha256':sha(P/'FIRSTWORD-SCENE01-native-D.blend'),'actual_D_source_color_witness_F115':{'source_sage_wall_rgb_median':[132,152,132],'D_sage_wall_rgb_median':[124,163,157],'source_concrete_rgb_median':[208,210,206],'D_concrete_rgb_median':[180,211,224],'source_lawn_rgb_median':[114,177,90],'D_lawn_rgb_median':[100,154,89]},'actual_E_native_lights_before':before,'actual_E_native_lights_after':colors(),'physical_world_only':'Separate blue source sky camera rays and neutral natural ambient scene illumination, neutral-warm local face/facade actual area lights. Not a blanket grade. Actual E source anchor colour/render proof pending.','source_shadow_preserved':bool(S.eevee.use_shadows),'exact_D_cameras':sha(P/'scene-D-camera-solve.json'),'exact_D_native_props':sha(P/'scene-D-native-prop-track.json'),'exact_D_original_T1_map_preservation':sha(P/'scene-D-map-preservation.json'),'native_pose_geometry_unchanged':True},indent=2))
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(P/'FIRSTWORD-SCENE01-native-E.blend'),compress=True)
print('NATIVE E LIGHT ONLY SAVED. No render in this process.')
