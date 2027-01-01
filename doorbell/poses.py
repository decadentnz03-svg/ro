"""Blocking in the studio rig's X/right, Y/up, Z/towards the street coordinates."""
import numpy as np
from math import atan2, degrees, pi, sin
import stage
from engine import S, T, X, Y, Z

# One representative frame per editorial scene at 30 fps.
SHOTS = (
    (39, "choose"),
    (105, "ziggy_approach"),
    (158, "ziggy_rings"),
    (248, "empty_porch"),
    (306, "mimi_takes_turn"),
    (391, "mimi_rings"),
    (474, "mimi_peeks"),
    (568, "jax_notices_parcel"),
    (706, "jax_rings"),
    (841, "parcel_handoff"),
    (1012, "caught_peeking"),
)
CUTS = (0, 69, 141, 192, 282, 333, 432, 531, 600, 738, 912, 1080)
BUTTON = np.array([2.95, 4.12, -3.54])
PARCEL_REST = np.array([2.80, .34, 11.40])

def yaw_toward(a, b):
    return degrees(atan2(b[0]-a[0], b[2]-a[2]))

def ramp(f, a, b):
    k = max(0., min(1., (f-a)/(b-a)))
    return k*k*(3-2*k)

def lerp(a, b, t):
    return (1-t)*np.array(a) + t*np.array(b)

def hand_at(body, side, target):
    """A rigid R6 arm. The hand lies on the shoulder's reach sphere."""
    shoulder = (body @ np.array([side*1.5,.58,0.,1.]))[:3]
    delta = shoulder-np.asarray(target)
    delta /= np.linalg.norm(delta)
    width = np.cross(delta, body[:3,2])
    if np.linalg.norm(width) < .02:
        width = np.cross(delta,body[:3,0])
    width /= np.linalg.norm(width)
    pose = T(*shoulder)
    pose[:3,:3] = np.column_stack([width,delta,np.cross(width,delta)])
    return pose @ T(0,-.58,0)

def cast(who, x, z, yaw, *, ground=0., lean=0., mood='smile',
         sit=False, nod=0., turn=0., stride=0., gesture=(0.,0.), reach=None):
    hips = 1.18 if sit else 3.01 - .75*(1-np.cos(np.deg2rad(stride)))
    body = T(x,ground+hips,z) @ Y(yaw) @ X(lean)
    arm_pose = {0 if side==-1 else 1: hand_at(body,side,target)
                for side,target in (reach or {}).items()}
    stage.actor(who,body,mood,sit=sit,nod=nod,turn=turn,
                arms=gesture,out=(4,4),leg=stride,arm_pose=arm_pose)

def view(eye, target, lens=37):
    return {"eye": eye, "target": target, "lens": lens}

def frame(f):
    door, button = 0., 0.
    parcel = PARCEL_REST.copy()
    arm = False
    if f < 69:
        cast('j',5.0,11.5,-56,mood='cool',sit=True,nod=16,turn=-12)
        cast('a',7.9,13.1,-107,sit=True,mood='smirk',turn=18)
        cast('b',4.8,15.8,143,sit=True,mood='happy',gesture=(0,42))
        cam = view((13.8,7.25,23.0),(5.2,1.95,12.65),42)
    elif f < 141:
        z = lerp(12.2,-.3,ramp(f,69,140))
        w = 25*sin((f-69)*pi/9)
        cast('b',1.43,z,180,stride=w,gesture=(w,-w),mood='cool')
        cam = view((7.8,5.55,z+8.8),(1.0,3.15,z-4.3),34)
    elif f < 192:
        if f <= 167:
            button = ramp(f,149,158) - ramp(f,160,166)
            cast('b',1.45,-1.58,180,ground=.74,mood='cool',turn=-9,
                 reach={-1:BUTTON+np.array([0,0,.33*(1-button)])})
            cam = view((7.05,4.9,1.35),(2.30,4.05,-2.85),50)
        else:
            z = lerp(-1.58,7.2,ramp(f,168,192))
            cast('b',1.45,z,14,ground=.74*(1-ramp(f,168,174)),mood='panic',
                 stride=27*sin((f-168)*pi/7),gesture=(45,65))
            cam = view((7,5.3,10.4),(.8,3.0,z-2.0),35)
    elif f < 282:
        door = 56*(ramp(f,224,247)-ramp(f,266,281))
        cam = view((6.9,4.8,10.2),(.1,3.4,-3.3),43)
    elif f < 333:
        cast('j',5.0,11.5,-24,mood='cool',sit=True,nod=8,turn=14)
        cast('a',7.5,12.9,-36,mood='smirk',sit=True,gesture=(45,-10))
        cast('b',4.8,15.8,160,mood='shut',sit=True,nod=23,gesture=(25,28))
        cam = view((11.55,4.75,20.8),(6.5,1.97,13.25),46)
    elif f < 432:
        z = lerp(9.6,-1.58,ramp(f,333,380))
        rise = ramp(f,371,384)
        button = ramp(f,383,391)-ramp(f,395,402)
        contact = {-1:BUTTON+np.array([0,0,.38*(1-button)])} if f>=380 else None
        cast('a',1.45,z,180,ground=.74*rise,mood='cool',nod=-8,
             lean=11*(1-rise),stride=16*(1-rise)*sin((f-333)*pi/9),reach=contact)
        cam = view((6.7,3.65,2.0),(2.15,3.55,-2.7),46)
    elif f < 531:
        door = 56*(ramp(f,450,473)-ramp(f,518,530))
        x = lerp(-4.25,-6.20,ramp(f,478,509))
        cast('a',x,6.05,18,lean=10,mood='wow',turn=20,gesture=(21,34))
        cam = view((-14.0,4.9,13.6),(-2.05,2.75,-1.1),36)
    elif f < 600:
        cast('j',3.7,12.9,202,mood='cool',nod=23,turn=-9)
        cast('a',7.1,15.1,-142,mood='smirk',gesture=(62,3))
        cast('b',5.3,15.6,174,mood='smirk',gesture=(3,68))
        cam = view((10.3,6.4,7.8),(4.7,2.55,13.4),36)
    elif f < 738:
        t = ramp(f,620,694)
        x,z = lerp((3.45,12.3),(1.45,-1.58),t)
        ground=.74*ramp(f,681,694)
        lift = ramp(f,600,624)
        parcel = lerp(PARCEL_REST,(x-.95,2.22+ground,z-1.47),lift)
        button = ramp(f,698,706)-ramp(f,714,728)
        press = BUTTON+np.array([0,0,.35*(1-button)]) if f>=694 else parcel+[-.61,0,.2]
        cast('j',x,z,180,ground=ground,lean=14*(1-lift),nod=9,mood='cool',
             reach={-1:press,1:parcel+[.52,0,.30]})
        cam = view((7.7,4.8,3.35),(1.25,3.5,-2.5),41)
    elif f < 912:
        door = 67*ramp(f,756,817)
        handoff = ramp(f,821,864)
        parcel = lerp((.24,3.15,-2.94),(.10,3.4,-4.55),handoff)
        arm = f>=805
        cast('j',.85,-1.66,180,ground=.74,mood='smile',turn=28*ramp(f,867,909),
             reach={1:parcel+[.5,-.15,.21]} if f<858 else None)
        cam = view((7.4,4.8,5.6),(.1,3.55,-3.45),48)
    else:
        door = 67
        arm = False
        parcel = None
        cast('j',1.25,-1.37,-36,ground=.74,mood='smirk',turn=-17,gesture=(9,73))
        improvised = ramp(f,982,1012)
        cast('a',-4.6,7.0,-155,mood='wow',turn=27,gesture=(23,29),lean=6*(1-improvised))
        cast('b',-6.6,7.85,-175,mood='panic',turn=29,gesture=(38,17),lean=-5*(1-improvised))
        cam = view((10.8,7.1,22.0),(-2.7,3.32,6.8),40)
    return {"camera": cam, "door": door, "button": button,
            "parcel": None if parcel is None else parcel.tolist(), "resident_arm": arm}
