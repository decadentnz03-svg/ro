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
        return (3.85-.86*t(f,142,182))/.63 - .47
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
        raise RuntimeError('EP11 V4 is restricted to GitHub Actions.')
    mode = engine.prog['cinematic']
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
    strength = .26 if f < 54 else (.67 if 142 <= f < 182 else .91)
    bloom = cv2.resize(glow,(width,height))[:,:,None] * np.array(
        [1.,.81,.52],dtype='f') * strength
    exposure = 1.03 - .24*t(f,39,46) + .24*t(f,50,55)
    frame = image.astype('f')*exposure-5
    frame += bloom * np.clip((265-frame)/135,0,1)
    if 50 <= f <= 62:
        # The exposure peaks on the cut, then resolves to the crown.
        flare = .72*(t(f,50,54)-t(f,54,62))
        frame += (np.array([255,247,221],dtype='f')-frame)*flare
    return np.clip(frame,0,255).astype('uint8')
