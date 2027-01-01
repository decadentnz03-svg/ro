"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Reusable Blender preflight. Run only in fair heavy slot before render; read-only to input native scene.
Usage inside Blender: blender -t 2 -b --python-exit-code 89 --python verify_required_native_misc.py -- native.blend required-misc.json output-proof.json
JSON inputs: {"required_images":[{"name":"Actor Misc 16","persistent":true}], "active_heads":[{"object":"Actor | Head","image":"Actor Misc 16"}]}
"""
import bpy as b,sys,json,hashlib,math
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==3
scene_path,requirements_path,out=map(lambda x:Path(x).resolve(),args)
requirements=json.loads(requirements_path.read_text());scene_sha=hashlib.sha256(scene_path.read_bytes()).hexdigest()
b.ops.wm.open_mainfile(filepath=str(scene_path),use_scripts=False)
checks=[];errors=[]
for row in requirements['required_images']:
 n=row['name'];im=b.data.images.get(n)
 if im is None:errors.append(f'MISSING original-step image: {n}');continue
 packed=bool(im.packed_file);fake=bool(im.use_fake_user);w,h=map(int,im.size)
 # Inspect multiple actual decoded image pixels so a packed-but-black image cannot silently pass.
 samples=[]
 if w>0 and h>0:
  for ux,uy in ((.05,.05),(.15,.5),(.5,.15),(.85,.5),(.5,.85),(.95,.95)):
   k=4*(min(h-1,round(uy*(h-1)))*w+min(w-1,round(ux*(w-1))))
   samples.append(list(im.pixels[k:k+4]))
 readable=bool(samples and all(len(p)==4 and all(math.isfinite(v) for v in p) for p in samples) and any(max(p[:3])>.04 for p in samples))
 if not packed:errors.append(f'UNPACKED: {n}')
 if row.get('persistent',True) and not fake:errors.append(f'INACTIVE STEP NOT PERSISTENT fake user: {n}')
 if not readable:errors.append(f'PACKED DECODE EMPTY/BLACK: {n}')
 checks.append(dict(name=n,packed=packed,fake_user=fake,dimensions=[w,h],readable_pixel_probe=readable,pixel_samples=samples))
heads=[]
for q in requirements.get('active_heads',[]):
 o=b.data.objects.get(q['object'])
 if o is None or not o.active_material or not o.active_material.use_nodes:
  errors.append(f'HEAD BINDING MISSING: {q["object"]}');continue
 n=o.active_material.node_tree.nodes.active;im=getattr(n,'image',None);actual=im.name if im else None
 if actual!=q['image']:errors.append(f'HEAD ACTIVE MISC MISMATCH: {q["object"]}: {actual}')
 heads.append(dict(head=q['object'],required=q['image'],actual=actual))
external=[im.name for im in b.data.images if im.source=='FILE' and not im.packed_file]
if external:errors.append('EXTERNAL UNPACKED IMAGE(S): '+', '.join(external))
out.write_text(json.dumps(dict(scene_sha256=scene_sha,actual_clean_reopen=True,status='PASS' if not errors else 'FAIL',required_image_checks=checks,active_heads=heads,external_unpacked=external,errors=errors,notes='Read-only technical verification; source-visual, native rig and actual motion review separate.'),indent=2))
assert not errors,errors
print('ACTUAL NATIVE MISC REOPEN TECHNICAL PASS',len(checks),scene_sha)
