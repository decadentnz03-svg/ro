"""EP11-only expressions and fixed costume proportions. Scene scale is in R6 units."""
from pathlib import Path
import numpy as np
from PIL import Image
import engine
from engine import T, S
from episodes.pov_acting import student, replace_part, record_limb

# Body scale, head enlargement relative to body. Both stay fixed through the cut.
SIZE = {'n': (.62, 1.41), 'a': (.58, 1.38), 'b': (.60, 1.37),
        'lead_f': (.55, 1.40), 'lead_m': (.59, 1.38), 'k': (.56, 1.43)}


def child(who, body, expression, *, anchor=None, **pose):
    """Pose in the original rig, then scale the whole rigid assembly about its soles."""
    root = body if anchor is None else anchor
    scale, ratio = SIZE[who]
    x, y, z = root[:3, 3]
    floor = y - 3
    shrink = T(x, floor, z) @ S(scale) @ T(-x, -floor, -z)
    start = len(engine.queue)
    # Guest rigs have separate trousers and shoes. Keep both planted in bows.
    feet = pose.pop('feet', None) if who in ('n', 'k') else None
    h = student(who, body, expression, **pose)
    if feet is not None:
        for i, leg in enumerate(feet):
            record_limb(leg)
            replace_part(start+1+5*i, leg @ T(0,.18,0) @ S(.989,1.64,.99))
            replace_part(start+2+5*i, leg @ T(0,-.8,.03) @ S(.995,.4,1.08))
    # The hair, headset and face all share the head pivot. Lift by the extra
    # chin radius along the body's up axis, even while bowing.
    pivot = h[:3, 3]
    up = body[:3, 1] * (.61 * (ratio - 1))
    head = shrink @ T(*(pivot + up)) @ S(ratio) @ T(*-pivot)

    seen_head = False
    for i in range(start, len(engine.queue)):
        mesh, buf, rgb, tex, kind, cast = engine.queue[i]
        m = np.frombuffer(buf, dtype='f').reshape(4, 4).T
        seen_head |= mesh is engine.meshes['head']
        # Theo's lapels and Ben's varsity patches are emitted AFTER the hair.
        # Classify those separately so they stay attached to the torso.
        offset = i - start
        garment = (who == 'n' and offset in (13,14,15,19,20)) or (who == 'k' and offset >= 13)
        accessory = seen_head and not garment
        updated = (head if accessory else shrink) @ m
        engine.queue[i] = (mesh, updated.T.astype('f').tobytes(), rgb, tex, kind, cast)
    if not seen_head:
        raise ValueError('No face for ' + who)
    return head @ h


# Complete, unaltered face panels from the owner's RbxFacePanelRig v0.1 by MrXen0.
PANELS = Path(__file__).with_name('ep11v4_assets') / 'textures' / 'Misc'
IDS = (8, 10, 23, 38, 45, 52, 70, 98)


def panel(number):
    if number not in IDS:
        raise ValueError('Missing Misc face ' + str(number))
    name = f'misc11_{number:04d}'
    key = 'face' + name
    if key not in engine.texs:
        with Image.open(PANELS / f'texture.{number:04d}.png') as im:
            engine.texture(key, im)
    return name


def jax_face(f):
    # Hold the grin through the spin. Switch expressions behind the whip pan.
    return panel(10 if f < 92 else 8)


def reaction(f, i):
    # Theo sees it first. Other children catch the look in succession.
    if f < 19 + i*2:
        return panel(98 if i in (1, 3) else 38)
    return panel((23, 45, 23, 52, 45, 52)[i])
