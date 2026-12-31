"""Export only actual existing native R5d transforms for future separate public CI recipe.
This is read-only numeric export, not source or native asset distribution, not dispatch or approval.
Requires actual current source-directed R5d native and actual prior public R4b recipe.
All other object local transforms/timing and every f79+ corrected object transform remain exact.
"""
from pathlib import Path
import bpy as b, sys, json, hashlib, math
P=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:];old=Path(args[0]);out=Path(args[1]);assert old.is_file() and not out.exists();sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=Path(b.data.filepath);assert sha(base)=='025f9316a5334715908e51168ca15afa4014f7782fc928d8e48e9b039912af8c';D=json.loads(old.read_text());assert D['cloud_native_reference_sha256']=='23106cb17b838d091e49f837f1cfcf48fd83d3622a5ab2300384923ae40fff42' and len(D['frames'])==130
assert D['source_reference_sha256']=='aecc03f6061811819399625638e9268feda546d54be36248199711124be41dfc'
S=b.context.scene;N=('Mom','Mom Left Arm','P-CLIPPER');summary=[]
def tr(o):
 assert o.rotation_mode in ('QUATERNION','XYZ');return {'location':[float(x) for x in o.location],'rotation_mode':o.rotation_mode,'rotation':[float(x) for x in (o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler)],'scale':[float(x) for x in o.scale]}
def diff(a,c):
 assert a['rotation_mode']==c['rotation_mode'];rot=max(abs(x-y) for x,y in zip(a['rotation'],c['rotation']));
 if a['rotation_mode']=='QUATERNION':rot=min(rot,max(abs(x+y) for x,y in zip(a['rotation'],c['rotation'])))
 return max(rot,max(abs(x-y) for x,y in zip(a['location'],c['location'])),max(abs(x-y) for x,y in zip(a['scale'],c['scale'])))
for row in D['frames']:
 f=row['ordinal'];assert row['source_pts_numeric']==f*256;S.frame_set(f);S.camera=b.data.objects[row['active_camera']];b.context.view_layer.update();changed=[]
 for name,prior in row['transforms'].items():
  v=tr(b.data.objects[name]);d=diff(prior,v)
  if name not in N or f>=79:assert d<1e-6,(f,name,d)
  if name in N:
   if v!=prior:changed.append({'object':name,'numeric_max_absolute_delta':d});row['transforms'][name]=v
 assert int(b.data.objects['Jax | Head']['Misc ID'])==row['JAX_native_Misc_id'] and int(b.data.objects['Mom | Head']['Misc ID'])==row['MOM_native_Misc_id']
 summary.append({'ordinal':f,'changed_authorized_existing_transform_channels':changed})
D['scope']='Actual narrow source-directed R5d correction numeric-only; same source scene, exact same native body rig/Misc/lighting/camera/environment; newly reconstructed GitHub hosted lineage separate. No source pixels, private native or final approval.';D['historical_R4b_numeric_recipe_sha256']=sha(old);D['cloud_native_reference_sha256']=sha(base);D['source_action_correction']='Existing native Mom root yaw/pivot and held clipper rigid rotation exact, actual source hard turn f72->73; no other transforms changed; f79+ same actual evaluated dependencies.';D['exact_authorized_transform_delta_report']=summary
out.write_text(json.dumps(D,indent=2)+'\n');print('ACTUAL_R5d_PUBLIC_SAFE_NUMERIC_RECIPE',sha(out),out.stat().st_size,flush=True)
