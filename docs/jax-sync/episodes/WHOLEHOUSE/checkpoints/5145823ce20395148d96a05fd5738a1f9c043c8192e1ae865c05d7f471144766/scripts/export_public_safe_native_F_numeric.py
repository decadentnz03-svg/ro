"""Export authored numeric object/animation deltas only. No donor mesh/texture/source pixels, native files, credentials or private file identifiers."""
import bpy as b,hashlib,json
from pathlib import Path
O=Path(__file__).parent;R=O.parents[1];S=b.context.scene;h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
native=Path(b.data.filepath);assert native.name.endswith(('-F.blend','-F2.blend','-F3.blend','-F4.blend','-F4b.blend'));tag=native.stem.rsplit('-',1)[-1]
COLS=['WH_SCENE01_ADDITIVE_STAGE','WH_SCENE01_ORIGINAL_NATIVE_CAST','WH_SCENE01_SOURCE_PROPS','WH_SCENE01_SOURCE_VFX_CAPTIONS','WHOLEHOUSE_HERO_PORTABLE_HOME','WHOLEHOUSE_SOURCE_ROAD_COMPONENTS']
obs={o for n in COLS for o in b.data.collections[n].all_objects};assert len(S.objects)-len(obs)==5751
def matrix(m):return [[float(x) for x in row] for row in m]
def keys(a):
 ad=a.animation_data
 if not ad or not ad.action:return []
 out=[]
 for fc in ad.action.fcurves:
  out.append({'path':fc.data_path,'index':fc.array_index,'keys':[[float(k.co.x),float(k.co.y),k.interpolation] for k in fc.keyframe_points]})
 return out
def tr(o):
 row={'name':o.name,'type':o.type,'collections':[c.name for c in o.users_collection if c.name in COLS],'parent':o.parent.name if o.parent else None,'parent_type':o.parent_type,'parent_bone':o.parent_bone,'matrix_parent_inverse':matrix(o.matrix_parent_inverse),'location':list(o.location),'rotation_mode':o.rotation_mode,'quaternion':list(o.rotation_quaternion),'euler':list(o.rotation_euler),'scale':list(o.scale),'hide_render':bool(o.hide_render),'hide_viewport':bool(o.hide_viewport),'animation':keys(o)}
 if o.type=='ARMATURE':row['native_bone_pose_rotation_mode']={p.name:p.rotation_mode for p in o.pose.bones}
 if o.type=='CAMERA':row['data']={'name':o.data.name,'lens':o.data.lens,'clip_start':o.data.clip_start,'clip_end':o.data.clip_end,'sensor_fit':o.data.sensor_fit,'sensor_height':o.data.sensor_height,'animation':keys(o.data)}
 if o.type=='LIGHT':row['data']={'name':o.data.name,'type':o.data.type,'energy':o.data.energy,'color':list(o.data.color),'shape':o.data.shape if o.data.type=='AREA' else None,'size':o.data.size if o.data.type=='AREA' else None,'angle':o.data.angle if o.data.type=='SUN' else None,'animation':keys(o.data)}
 if o.type=='FONT':row['data']={'size':o.data.size,'offset':o.data.offset,'body':o.data.body}
 if o.type=='MESH' and o.name.startswith('WH source physical cyan roof overlap seam'):
  # These 16 meshes are entirely authored in E, not donor/third-party/raw scene geometry.
  row['authored_seam_geometry']={'name':o.data.name,'vertices':[list(v.co) for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons],'material':o.data.materials[0].name}
 if o.type=='MESH' and o.name=='WH authored source observed native pan heating disk':
  row['authored_heat_disk_geometry']={'name':o.data.name,'vertices':[list(v.co) for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons],'material':o.data.materials[0].name}
 return row
S.frame_set(1);b.context.view_layer.update();rows=[tr(o) for o in sorted(obs,key=lambda x:x.name)]
# Capture exact source-supported visible native state numerically for independent hosted runner proof, not a native binary or source shot.
roles=['DAD | R6','Jax','Brother','Mom','EdgeMover','WH portable house move root','WH source carton Dad 0 | MovingBox asset root','WH source Jax carton | MovingBox asset root','WH actual licensed native pan | FryingPan asset root','WH actual licensed native egg | FriedEgg asset root','WH source semantic camera']
witness=[]
for n in [0,46,65,90,144,166,205,253,310,350,368]:
 S.frame_set(n+1);b.context.view_layer.update();witness.append({'ordinal':n,'source_pts':n*256,'world_matrices':{name:matrix(b.data.objects[name].matrix_world) for name in roles},'native_Dad_bone_pose_matrices':{p.name:matrix(p.matrix) for p in b.data.objects['DAD | R6'].pose.bones},'native_R6_joint_world_matrices':{name:matrix(b.data.objects[name].matrix_world) for role in ('Jax','Brother','Mom','EdgeMover') for part in ['Torso','Head','Left Arm','Right Arm','Left Leg','Right Leg'] for name in [role+' '+part]},'lens':S.camera.data.lens})
S.frame_set(1);b.context.view_layer.update();proof={'schema':'WH-numeric-reconstruction-F-v1','actual_source_native_checkpoint_sha256':h(native),'logical_source_clock':'60fps; source ordinal n maps Blender n+1 and PTS n*256','retained_original_T1_sha256':'67e4d38004c58212c52f0a462712dbf6d6ef028e54e1d714bc166599c0d20f19','retained_original_T1_fingerprint':'eb7c24370ce515cdbc007c2974a479071d19be7bac2f712e6b82f9f0234e1ee9','source_project_pin':'80a4d152e7f34c38513b5b0d8279552b41dc468f','current_existing_Misc_track_map':json.loads(S['WH_source_misc_existing_tracks']),'numeric_additive_objects':rows,'actual_native_numeric_anchor_witnesses':witness,'authored_seam_mesh_count':sum('authored_seam_geometry' in x for x in rows),'notes':'Numerical authored transforms, native existing rig curve values and public-source static source reconstruction only. No body/face/asset geometry or texture bytes, source pixels or source video. A hosted technical probe must validate actual upstream donor geometry, hierarchy and original T1 and anchor world matrices; it is not current scene approval or same native binary.'}
out=O/'evidence'/f'public-safe-native-{tag}-numeric-reconstruction.json';out.write_text(json.dumps(proof,separators=(',',':')));print('ACTUAL PUBLIC-SAFE NUMERIC F export',h(out),out.stat().st_size,len(rows),flush=True)
