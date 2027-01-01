"""Actual exact pinned stock DOG03 decompose at n346, raw evaluated numerical evidence, no render."""
import bpy as b,sys,json,hashlib,gzip,math
from pathlib import Path
root,stockfile,out,collector=map(Path,sys.argv[sys.argv.index('--')+1:])
H=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert H(Path(b.data.filepath))=='4d56643021f583099d5e16d00dc02c8ce990d0362a6e9923b36608a34f479b8f'
assert H(collector)=='0c16bb9720991ec36acbf2967c79628aa5dd76dac872a72eb2109cc156a148b9'
# Unmodified pinned stock implementation prefix. No collector execution hidden elsewhere.
src=collector.read_text();marker='args=sys.argv[sys.argv.index("--")+1:]';assert src.count(marker)==1;ns={};exec(compile(src.split(marker)[0],str(collector),'exec'),ns)
inventory=json.loads((root/'inventory.json').read_text());A=json.loads(stockfile.read_text());assert A['native_sha256']==H(Path(b.data.filepath))and A['frame_range']==[346,346]and A['blender_first_frame']==91
S=b.context.scene;S.frame_set(91);d=b.context.evaluated_depsgraph_get()
parts={};rows=[]
for p in inventory['actors']['DOG03']['parts']:
 o=S.objects[p['object']];st=ns['object_state'](o,d);rows.append([p['part_id'],st]);e=o.evaluated_get(d)
 extra={'object':o.name,'state_digest':ns['sha'](st),'stock_state':st,'actual_unrounded_world':[[float(v)for v in x]for x in e.matrix_world],'object_location':[float(v)for v in o.location],'object_rotation_euler':[float(v)for v in o.rotation_euler],'object_scale':[float(v)for v in o.scale],'modifiers':[[x.name,x.type,bool(x.show_viewport),bool(x.show_render)]for x in o.modifiers]}
 if o.type=='MESH':
  m=e.to_mesh();uv=m.uv_layers.active
  extra['eval_mesh']={'vertices':[[float(x)for x in v.co]for v in m.vertices],'polygons':[[list(p.vertices),int(p.material_index),list(p.loop_indices)]for p in m.polygons],'UV':None if uv is None else [[float(x)for x in v.uv]for v in uv.data]};e.to_mesh_clear()
 parts[p['part_id']]=extra
digest=ns['sha'](rows);assert digest==A['frames']['346']['fixed']['cast']['DOG03'],(digest,A['frames']['346']['fixed']['cast']['DOG03'])
data={'schema':1,'method':'actual exact pinned stock object_state per part and full raw evaluated DOG03 mesh arrays','native_sha256':H(Path(b.data.filepath)),'inventory_sha256':H(root/'inventory.json'),'stock_sha256':H(stockfile),'stock_DOG03_digest':digest,'n':346,'F':692,'PTS':177152,'camera':S.camera.name,'parts':parts,'scope':'No visual render. Actual evaluated state decomposition exactly reconstructs stock fixed cast digest.'}
raw=(json.dumps(data,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':'))+'\n').encode()
with gzip.GzipFile(filename='',mode='wb',fileobj=out.open('wb'),mtime=0,compresslevel=9)as f:f.write(raw)
print('Exact DOG03 cast digest',digest,'parts',len(parts),'raw bytes',len(raw),'compressed sha',H(out),flush=True)
