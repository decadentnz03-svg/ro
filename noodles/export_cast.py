"""Serialize studio draw calls and texture atlases for Blender's lighting pass."""
import json
from pathlib import Path
import sys
from types import ModuleType
import numpy as np

root = Path(sys.argv[1]).resolve()
root.mkdir(parents=True, exist_ok=True)
(root/'textures').mkdir(exist_ok=True)

# Capture data at the original upload functions. This executes the pinned
# studio engine without changing its geometry, UVs, or animation code.
path = Path('engine.py').resolve()
source = path.read_text()
geometry = ' b=ctx.buffer(a);idx=ctx.buffer(np.array(ind,\'i\'))'
texture = " img=img.convert('RGBA');t=ctx.texture(img.size,4,img.tobytes())"
assert source.count(geometry)==source.count(texture)==1
source = source.replace(geometry, " captured_meshes[name]=(a,np.asarray(ind).reshape(-1,3))\n"+geometry)
source = source.replace(texture, " captured_images[name]=img.convert('RGBA').copy()\n"+texture)
engine = ModuleType('engine')
engine.__file__ = str(path)
engine.captured_meshes, engine.captured_images = {}, {}
sys.modules['engine'] = engine
exec(compile(source, str(path), 'exec'), engine.__dict__)

import stage
import poses

stage.select_cast('jax20_ai1')
scenes = []
texture_names = set()
mesh_names = set()
frames = [int(f) for f in sys.argv[2].split(',')]
assert all(f in poses.STILLS or 0 <= f < 75 for f in frames)
for f in frames:
    title = str(f)
    scene = poses.frame(f)
    names = {id(value): key for key, value in engine.meshes.items()}
    parts = []
    for geo, transform, color, tex, kind, _ in engine.queue:
        key = names[id(geo)]
        matrix = np.frombuffer(transform, dtype='f').reshape(4,4).T
        assert np.isfinite(matrix).all()
        parts.append((key, matrix.tolist(), color, tex, kind))
        mesh_names.add(key)
        if tex:
            texture_names.add(tex)
    if f < 75:
        # Shoulder and wrist parts may rotate but must keep their original lengths.
        for key, matrix, _, _, _ in parts:
            if key in ('Left Arm', 'Right Arm', 'Torso'):
                basis = np.array(matrix)[:3,:3]
                assert np.allclose(basis.T @ basis, np.eye(3), atol=1e-5), (f, key)
        assert sum(key == 'head' for key,*_ in parts) == 3
    engine.queue.clear()
    scene.update(frame=f, name=title, parts=parts)
    scenes.append(scene)

assert len(scenes)==len(frames)
assert all(not t.startswith('face') or t.startswith('faceMisc') for t in texture_names)
for key in sorted(texture_names):
    engine.captured_images[key].save(root/'textures'/f'{key}.png')
meshes = {}
for key in sorted(mesh_names):
    vertices, indices = engine.captured_meshes[key]
    meshes[key] = [vertices.tolist(), indices.tolist()]
(root/'cast.json').write_text(json.dumps(dict(meshes=meshes,scenes=scenes),separators=(',',':')))
print(f'{len(scenes)} poses, {len(meshes)} meshes, {len(texture_names)} texture atlases')
