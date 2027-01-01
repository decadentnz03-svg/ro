"""Check matrices and panel provenance without rasterization or frame export.
From jax_donut: PYTHONPATH=.:../studio:.. python ../studio/check_blocking11v4.py
"""
import hashlib
import json
import numpy as np
import engine
import stage
from episodes import ep11v4 as film
from episodes.ep11v4_acting import PANELS, IDS
from episodes.pov_acting import performance
from check_routes11v4 import routes, check_poses
from episodes.ep11v4_clock import END


def check():
    stage.select_cast('jax20_ai1')
    hashes = json.loads((PANELS.parents[1]/'panels.json').read_text())
    for index in IDS:
        path = PANELS/f'texture.{index:04d}.png'
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
            raise ValueError('Misc panel mismatch: ' + path.name)
    report = routes()
    poses, panels, points = {}, set(), []
    for f in range(END):
        engine.queue.clear()
        film.reset()
        if f < 54:
            film.classroom(f)
        else:
            film.coronation(f)
        if not np.isfinite(engine.VP).all():
            raise ValueError('Invalid lens')
        faces = []
        for mesh, data, _, tex, kind, _ in engine.queue:
            if mesh is not engine.meshes['head']:
                continue
            if kind != 3 or not tex.startswith('facemisc11_'):
                raise ValueError((f, tex))
            number = int(tex.split('_')[-1])
            panels.add(number)
            m = np.frombuffer(data,dtype='f').reshape(4,4).T
            faces.append((number, m))
        if len(faces) != (6 if 20 <= f < 40 else 7 if f < 54 else 13):
            raise ValueError(('cast',f))
        if f < 54:
            for _, head in faces[:6]:
                if not .71 < np.linalg.norm(head[:3,0]) < .90:
                    raise ValueError(('child size',f))
        ref, head = faces[-1 if f < 54 and not 20 <= f < 40 else 0]
        expected = 23 if 20 <= f < 40 else 10 if f < 92 else 8
        if ref != expected:
            raise ValueError(('lead expression',f,ref))
        center = engine.VP @ head[:,3]
        pos = center[:2] / center[3]
        if center[3] < .2 or max(abs(pos)) >= .99:
            raise ValueError(('lead framing',f,pos))
        points.append(pos)
        poses[str(f)] = performance()
    if panels != set(IDS):
        raise ValueError(('Unused or unknown panel',panels))
    report['blocking'] = check_poses(poses)
    report['face_panels'] = sorted(panels)
    report['max_center_offset'] = np.max(np.abs(points),axis=0).tolist()
    engine.queue.clear()
    return report


if __name__ == '__main__':
    print(json.dumps(check(),indent=2))
