"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Convert exact source GLB meshopt buffers and KTX2 texture PNG with project-local decoders, no new model."""
from pathlib import Path
import hashlib,json,struct,subprocess
E=Path(__file__).resolve().parents[1];P=E/'preflight/props';D=E/'scene001/asset-tools';T=D/'textures'
src=P/'banknote-stack-v1-lod0.glb';out=P/'banknote-stack-v1-blender-compatible.glb'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(src)=='e18717706f657f93f28d0be374c333168e04ae4c4e8bd5e68b944e2196d4874f'
d=src.read_bytes();n=struct.unpack_from('<I',d,12)[0];doc=json.loads(d[20:20+n]);buf=bytearray(d[20+n+8:]);T.mkdir(exist_ok=True)
decoder=D/'node_modules/basis_universal/bin/basisu'
for im in doc['images']:
 view=doc['bufferViews'][im['bufferView']];ktx=T/(im['name']+'.ktx2');ktx.write_bytes(buf[view['byteOffset']:view['byteOffset']+view['byteLength']])
 png=T/(im['name']+'_unpacked_rgba_BC7_RGBA_0_0000.png')
 if not png.exists():subprocess.run([str(decoder),'-unpack','-no_ktx','-format_only','6','-file',str(ktx)],cwd=T,stdout=subprocess.DEVNULL,check=True)
 assert png.exists()
js="""
import fs from 'node:fs';
import { MeshoptDecoder } from './node_modules/meshoptimizer/index.js';
await MeshoptDecoder.ready;
const input=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
for (const q of input) {
 const raw=fs.readFileSync(q.source),out=new Uint8Array(q.count*q.stride);
 MeshoptDecoder.decodeGltfBuffer(out,q.count,q.stride,raw,q.mode,q.filter||'NONE');
 fs.writeFileSync(q.output,out);
}
"""
script=D/'decode-meshopt.mjs';script.write_text(js)
jobs=[];for_views=[]
for i,v in enumerate(doc['bufferViews']):
 ext=v.get('extensions',{}).get('EXT_meshopt_compression')
 if ext is None:continue
 compressed=D/f'view{i}-meshopt.bin';compressed.write_bytes(buf[ext['byteOffset']:ext['byteOffset']+ext['byteLength']]);raw=D/f'view{i}-decoded.bin'
 jobs.append(dict(source=str(compressed),output=str(raw),count=ext['count'],stride=ext['byteStride'],mode=ext['mode'],filter=ext.get('filter','NONE')));for_views.append((i,raw))
j=D/'meshopt-jobs.json';j.write_text(json.dumps(jobs));subprocess.run(['node',str(script),str(j)],cwd=D,check=True)
def append(data):
 while len(buf)%4:buf.append(0)
 off=len(buf);buf.extend(data);return off
decoded=[]
for i,raw in for_views:
 v=doc['bufferViews'][i];r=raw.read_bytes();assert len(r)==v['byteLength'];off=append(r);v['buffer']=0;v['byteOffset']=off;v.pop('extensions',None);decoded.append(dict(view=i,decoded_bytes=len(r),decoded_sha256=sha(raw)))
textures=[]
for im in doc['images']:
 png=T/(im['name']+'_unpacked_rgba_BC7_RGBA_0_0000.png');v=doc['bufferViews'][im['bufferView']];raw=png.read_bytes();off=append(raw);v.update(buffer=0,byteOffset=off,byteLength=len(raw));im['mimeType']='image/png';textures.append(dict(name=im['name'],source_ktx2_sha256=sha(T/(im['name']+'.ktx2')),actual_transcoded_png_sha256=sha(png),decode='BasisU1.16.4 BC7 RGBA → PNG mip0 source donor; geometry decode exact, texture transcode minor quantization possible'))
for t in doc['textures']:
 e=t.get('extensions',{}).pop('KHR_texture_basisu',None)
 if e:t['source']=e['source']
 if not t.get('extensions'):t.pop('extensions',None)
for k in ('extensionsUsed','extensionsRequired'):doc[k]=[x for x in doc.get(k,[]) if x not in ('EXT_meshopt_compression','KHR_texture_basisu')]
doc['buffers']=[{'byteLength':len(buf)}];jsb=json.dumps(doc,separators=(',',':')).encode();jsb+=b' ' *((-len(jsb))%4);buf+=b'\0' *((-len(buf))%4)
out.write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(jsb)+8+len(buf))+struct.pack('<I4s',len(jsb),b'JSON')+jsb+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
proof=dict(original_source_glb_sha256=sha(src),converted_glb_sha256=sha(out),converted_bytes=out.stat().st_size,license='CC0-1.0 tevy source asset, source original topology/UV/accessors unchanged',source='https://tevy.dev/models/banknote-stack/v1/lod0.glb',meshopt_decoder='meshoptimizer 1.3.0 official MeshoptDecoder lossless buffer decompression',texture_transcoder='basis_universal 1.16.4-1 BasisU actual donor texture transcode BC7 RGBA PNG mip0',decoded_buffer_views=decoded,donor_textures=textures)
(P/'banknote-actual-conversion-proof.json').write_text(json.dumps(proof,indent=2));print('ACTUAL CONVERTED DONOR',sha(out),out.stat().st_size,flush=True)
