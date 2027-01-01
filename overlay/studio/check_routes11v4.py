"""Check the POV pivot, contacts, framing and measured performance."""
import json
from pathlib import Path

import numpy as np
from episodes.ep11v4 import school_pose
from episodes.ep11v4_clock import CUTS, END
from episodes.pov_acting import low
import performance

ROOT = Path(__file__).resolve().parent
SOURCE_CUTS = [0, 40, 80, 108, 184, 284, 364, 400, 434, 492]


def routes():
    if SOURCE_CUTS != [2*f for f in CUTS[:-1]] or END != 297:
        raise ValueError("The cut grid has drifted from the source.")
    pivot = [school_pose(f) for f in range(40, 54)]
    soles = [float(min(low(foot) for foot in legs)) for _, legs, _ in pivot]
    if min(soles) < .018 or max(soles) > .024:
        raise ValueError("Lost floor contact on the classroom pivot.")
    return {"first_frame_60fps": SOURCE_CUTS, "sole_range": [min(soles), max(soles)]}


def check_poses(rows):
    spec = json.loads((ROOT/'episodes/ep11v4.scenes.json').read_text())
    brief = json.loads((ROOT/'templates/ep11v4.brief.json').read_text())
    required = set(spec['contacts'])
    for scene in spec['scenes'].values():
        a, b = scene['frames']
        required.update([a, (a+b)//2, b-1])
    if not required.issubset(map(int, rows)):
        raise ValueError("Incomplete shot coverage")
    return performance.verify(brief['performance'], spec, rows, sorted(map(int, rows)))


def pixels(f, rgb):
    # Exclude the persistent POV caption. A sky-only shot once passed a
    # full-frame contrast check while hiding Jax and the whole platform.
    action = rgb[round(len(rgb)*.27):round(len(rgb)*.84):3, ::3].astype('f')
    red, green, blue = action.transpose(2, 0, 1)
    if action.std() < 15:
        raise ValueError(f"Low detail at {f}")
    if 20 <= f < 40:
        return
    if f >= 246:
        # The hot core of the new entrance is warm ivory, not saturated gold.
        if np.mean((red > 180) & (green > 142) & (red > blue+10)) < .001:
            raise ValueError(f"Lost palace at {f}")
        if np.mean((red > 105) & (red > blue*1.7) & (red > green*2.1)) < .002:
            raise ValueError(f"Lost carpet at {f}")
    elif 53 <= f <= 57:
        # Check the warm transition independently of coat saturation.
        if np.mean((red > 160) & (green > 150) & (blue > 125)) < .03:
            raise ValueError(f"Missing light spill at {f}")
    elif not 92 <= f <= 93:
        if np.mean((blue > red+35) & (blue > green+16) & (blue > 110)) < .001:
            raise ValueError(f"Missing blue costume at {f}")


if __name__ == '__main__':
    Path('../out/routes.json').write_text(json.dumps(routes(), indent=2))
