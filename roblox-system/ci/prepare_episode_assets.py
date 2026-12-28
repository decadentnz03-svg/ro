"""Prepare small redistributable derivatives of licensed model cache for hosted runner.
GLB exports preserve actual source geometry, materials and transforms. No secret or user asset."""
import sys,json,hashlib,zipfile
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'04_blender/scripts'))
from common import ROOT,AS,gltf
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 spec=json.loads((ROOT/'local/ep01-public-spec.json').read_text());out=ROOT/'05_output'/'ep01-public-derived';out.mkdir(exist_ok=True);rows=[]
 for it in spec['sketchfab']:
  uid=it['uid'];record=json.loads((AS/'sketchfab'/uid/'source.json').read_text());assert record['license']=='CC BY' and record['author']
  dest=out/'04_blender'/'assets'/'sketchfab'/uid/'model'/'scene.glb';dest.parent.mkdir(parents=True,exist_ok=True)
  if dest.exists():
   rows.append({'uid':uid,'source':record,'derived_sha256':sha(dest),'bytes':dest.stat().st_size,'texture_limit':it['max_texture_px']});continue
  bpy.ops.wm.read_factory_settings(use_empty=True);obs=gltf(uid,'Source')
  for o in list(obs):
   name=o.name
   # Only used street props, not 56-prop showroom; original cinema text replaced with custom 2D sign.
   remove=(uid.startswith('8013d8e6') and not any(p in name for p in ['Wood Bench_36','Bench Support_37','Street Light_54','Post Box_55','Fire Hydrant_52'])) or (uid.startswith('29f204') and 'Text' in name)
   if uid.startswith('3f713') and any(k in name for k in ['SCH_Ceilings','SCH_Walls_Interior','SCH_Lockers','SCH_Floors.001','SCH_Floors.002','SCH_Floors.004','SCH_Floors.005','SCH_Floors.006','SCH_Details.002','SCH_Details.003']):remove=True
   if remove:obs.remove(o);bpy.data.objects.remove(o,do_unlink=True)
  used=set()
  for o in obs:
   for m in o.data.materials:
    if m and m.use_nodes:
     for n in m.node_tree.nodes:
      if n.type=='TEX_IMAGE' and n.image:used.add(n.image)
  for im in used:
   w,h=im.size;limit=it['max_texture_px']
   if max(w,h)>limit:
    scale=limit/max(w,h);im.scale(max(1,round(w*scale)),max(1,round(h*scale)));im.pack()
  bpy.ops.object.select_all(action='DESELECT')
  for o in obs:o.select_set(True)
  bpy.context.view_layer.objects.active=obs[0]
  opts=dict(filepath=str(dest),export_format='GLB',use_selection=True,export_apply=True,export_image_format='AUTO',export_jpeg_quality=82)
  # Geometry compression is reversible to quantized positions, design/materials unchanged.
  try:bpy.ops.export_scene.gltf(**opts,export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=7)
  except Exception:bpy.ops.export_scene.gltf(**opts)
  (dest.parent.parent/'source.json').write_text(json.dumps(record,ensure_ascii=False,indent=2))
  rows.append({'uid':uid,'source':record,'derived_sha256':sha(dest),'bytes':dest.stat().st_size,'texture_limit':it['max_texture_px'],'modifications':'Exported GLB; texture resizing for preview; selected street props and removed cinema title text/school unused interior as appropriate; attribution preserved.'})
  print('DERIVED',uid,dest.stat().st_size,flush=True)
 (out/'ci').mkdir(exist_ok=True);(out/'ci/ep01-asset-provenance.json').write_text(json.dumps({'scope':'CC BY environment derivatives only','models':rows},ensure_ascii=False,indent=2))
 zpath=ROOT/'05_output'/'ep01-public-assets.zip'
 with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for p in sorted(out.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(out))
 print('PACKED_DERIVED',zpath.stat().st_size,sha(zpath),flush=True)
if __name__=='__main__':main()
