"""Lens and exposure for the EP11 classroom and coronation."""
import os
import cv2
import numpy as np
import engine
from episodes.pov_acting import t


def focus_distance(f):
    # Axial distance to the front of the face, matching the orbit camera.
    if f < 20:
        return (2.88-.26*t(f,0,20))/.79 - .52
    if f < 40:
        return (5.81-1.82*t(f,20,40))/.94 - .54
    if f < 54:
        return (4.86+1.03*t(f,40,54))/1.24 - .46
    if 142 <= f < 182:
        return (4.65-.53*t(f,142,182))/.63 - .47
    return None


def depth_focus(image, focus):
    height,width = image.shape[:2]
    # Perspective depth of the shared engine. Work with reciprocal distance
    # so equally out-of-focus objects on either side blur by the same amount.
    raw = engine.fbo.read(attachment=-1, components=1, dtype='f4', alignment=1)
    depth = np.frombuffer(raw, dtype='f').reshape(height,width)[::-1]
    error = np.abs((2.002-2*depth)/.1001 - 1/focus)
    coc = np.clip((error-.037)*8.5,0,1)[:,:,None]
    blur = cv2.GaussianBlur(image, (0,0), width*.0048)
    return (image+(blur.astype('f')-image)*coc).astype('uint8')


def photograph(f, render):
    if os.environ.get('GITHUB_ACTIONS') != 'true':
        raise RuntimeError('EP11 V5 is restricted to GitHub Actions.')
    mode = engine.prog['cinematic']
    shot = shot_id(f)
    engine.prog['shot'].value = float(shot)
    old = mode.value
    try:
        mode.value = 1. if f < 54 else 2.
        image = render()
    finally:
        mode.value = old
    focus = focus_distance(f)
    if focus is not None:
        image = depth_focus(image, focus)
    height,width = image.shape[:2]
    small = cv2.resize(image,(270,480),interpolation=cv2.INTER_AREA)
    # Diffusion is driven by actual sources and bright edges, keeping dark hair
    # and black panel linework readable when the actor crosses the doorway.
    values = cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
    highlights = cv2.subtract(values,196)
    glow = cv2.addWeighted(cv2.GaussianBlur(highlights,(0,0),3),.65,
                           cv2.GaussianBlur(highlights,(0,0),16),.80,0)
    strength = (.23,.32,.47,.88,.86,.81,.74,.76,.67,.71)[shot]
    bloom = cv2.resize(glow,(width,height))[:,:,None] * np.array(
        [1.,.70,.27],dtype='f') * strength
    exposure = (1.01,1.06,.86,1.,1.14,.99,1.,1.02,1.1,.76)[shot]
    frame = image.astype('f')*exposure-5
    frame += bloom * np.clip((265-frame)/135,0,1)
    if 50 <= f <= 62:
        # The exposure peaks on the cut, then resolves to the crown.
        flare = .72*(t(f,52,54)-t(f,54,62))
        frame += (np.array([255,247,221],dtype='f')-frame)*flare
    return np.clip(frame,0,255).astype('uint8')

from pathlib import Path
from bisect import bisect_right
import json
from episodes.ep11v4_clock import CUTS

REFERENCE=json.loads(Path(__file__).with_name('ep11v5_luma.json').read_text())


def shot_id(f):
    return bisect_right(CUTS,f)-1


def print_grade(rgb,f):
    """Smooth, monotone luminance curve. Only reference statistics enter the grade."""
    shot=shot_id(f)
    start,end=CUTS[shot:shot+2]
    y=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    crop=y[440:1700:3,::3]
    counts=np.bincount(crop.ravel(),minlength=256)
    rank=(counts.cumsum()-.5*counts)*100/crop.size
    # Never smooth through a cut or average the onset of the flash away.
    radius=0 if 40<=f<=59 else 2
    target=np.mean([REFERENCE['source'][k]['q'] for k in
                    range(max(start,f-radius),min(end,f+radius+1))],axis=0)
    x=np.arange(256)
    lut=np.interp(rank,np.arange(101),target)
    lut=np.convolve(np.pad(lut,(2,2),mode='edge'),[.06,.24,.4,.24,.06],'valid')
    amount=(.77,.78,.98,.84,.91,.90,.86,.84,.88,.79)[shot]
    result=cv2.LUT(y,np.rint(amount*lut+(1-amount)*x).astype('uint8'))
    # Scale darker colours proportionally. Roll bright colours towards white
    # only where pure gain would exceed the display gamut.
    yy=y.astype('f')
    ceiling=np.maximum(1,rgb.max(2).astype('f')-yy)
    gain=np.minimum((result.astype('f')+2)/(yy+2),(255.-result)/ceiling)
    lift=result-yy*gain
    out=rgb*gain[:,:,None]+lift[:,:,None]
    if shot==2:
        # Retain blue chroma in midtones as the room drops into shadow.
        blue=rgb[:,:,2].astype('f')
        mask=np.clip((blue-rgb[:,:,0]-32)/40,0,1)*np.clip((blue-rgb[:,:,1]-16)/32,0,1)
        added=mask*np.maximum(0,.82*blue-out[:,:,2])
        out[:,:,2]+=added
        # Pay for the cool reflection with less neutral fill on this fabric.
        # Keep the Rec.601 luminance close to the shadow curve.
        cost=.114*added
        red_cut=np.minimum(out[:,:,0],cost/.886)
        green_cut=np.minimum(out[:,:,1],(cost-.299*red_cut)/.587)
        out[:,:,0]-=red_cut
        out[:,:,1]-=green_cut
        remaining=np.maximum(0,cost-.299*red_cut-.587*green_cut)
        out[:,:,2]-=np.minimum(remaining/.114,np.maximum(0,out[:,:,2]-119))
    # Preserve local colour when the luminance curve lifts saturated fabric.
    # In particular, avoid forcing a blue sleeve to grey at the portal.
    source=rgb.astype('f')
    chroma=source.max(2)-source.min(2)
    retain=np.clip((chroma-22)/85,0,1)*np.clip((result.astype('f')-yy)/72,0,1)
    weight=(.30,.20,.10,.67,.68,.69,.76,.48,.45,.25)[shot]
    out+=(source-out)*(retain*weight)[:,:,None]
    # The doorway core is ivory. Amber is concentrated on the penumbra
    # and warm surfaces, with blue fabric excluded from the colour split.
    r,g,b=source.transpose(2,0,1)
    strength=(.44,.18,.60,.93,1.,1.,1.,.87,.85,.48)[shot]
    level=out[:,:,0]*.299+out[:,:,1]*.587+out[:,:,2]*.114
    mid=np.clip((level-32)/91,0,1)*np.clip((251-level)/48,0,1)
    warm=np.clip((r-b+14)/38,0,1)*np.clip((r-g+12)/16,0,1)
    red_surface=np.clip((r-g-27)/48,0,1)*np.clip((r-b-24)/42,0,1)
    amber=strength*mid*warm*(1-red_surface)
    out+=amber[:,:,None]*np.array([29.,-3.,-48.],dtype='f')
    # Protect the blue of the hoodie and the reds of the carpet separately.
    sat=np.clip((chroma-14)/62,0,1)*mid
    out+=(out-level[:,:,None])*(sat*.18)[:,:,None]
    if shot>=3:
        core=np.clip((level-213)/39,0,1)*np.clip((r-b+20)/30,0,1)
        out+=(np.array([255.,251.,234.],dtype='f')-out)*(.74*core)[:,:,None]
    if shot>=3:
        # Preserve red through the luminance remap and keep blue fabric
        # contrasted in the reverse shot even where the door lifts exposure.
        out+=(source-out)*(.58*red_surface)[:,:,None]
    if shot==4:
        blue_surface=np.clip((b-r-14)/55,0,1)*np.clip((b-g-10)/50,0,1)
        out+=(source-out)*(.76*blue_surface)[:,:,None]
    return np.clip(out,0,255).astype('uint8')
