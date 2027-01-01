"""Sixth grade POV. A classroom pivot becomes a coronation on the same downbeat."""
from functools import lru_cache
from math import pi, sin, cos
import cv2
import numpy as np
from PIL import Image, ImageDraw
import engine
from engine import camera, render, T, X, Y, Z, box, cyl, draw, S
from stage import room, desk
from episodes.ep11v2 import crown, court
from episodes.pov_acting import (
    t, pt, student, walk, reset, lens, arm, person,
    lit, label, firmament, font, pulse
)
from episodes.ep11v4_clock import END
from episodes.ep11v4_acting import child, panel, jax_face, reaction
from episodes.ep11v5_light import photograph, print_grade

def school_pose(f):
    # A short step off the board, then the rear foot comes around.
    turn = t(f, 38, 52)
    step = t(f, 39, 53)
    yaw = 6 + 26*t(f, 11, 24) + 147*turn
    return walk(.59*(1-step), 7.4-.76*step, yaw, 2*pi*step,
                sin(pi*step), 3*sin(pi*turn))

def classroom(f):
    room(False)
    box(T(0, 5, 13), 24, 12, .3, 'ffdfa9')
    box(T(0, 4.7, 12.72), 17, 6.8, .38, 'a86132')
    box(T(0, 4.7, 12.48), 16.6, 6.4, .15, '163844')
    box(T(0, 1.57, 12.25), 16.8, .11, .51, 'eda55e')
    for s in (-1, 1):
        desk(7*s, 6.1)
        desk(7*s, 1.2)
        for i in range(3):
            box(T(s*(3.29+i*1.32), 6.9+.18*sin(3*i), -5.18)@Z(6*s),
                1.04, 1.5, .04, ['ff9751','ffdb89','6dd4d7'][i])
    label(T(0, 7.39, -5.25), 'GRADE 6', 5.4, 1.15, '174457', 'fff4c3')
    label(T(4.4, 5.25, 12.35)@Y(180), '6', 2.6, 3.7, '163844', 'edf3df')
    for i in range(5):
        box(T(-4.2, 5.5-.45*i, 12.37), 2.7+.7*cos(i), .052, .04, 'bbd3c6')

    for i, (who, x, z) in enumerate([
        ('n',0,0), ('a',-2.91,-.39), ('b',2.91,-.39),
        ('lead_m',-1.51,-2.78), ('lead_f',1.51,-2.78), ('k',4.73,-2.72)
    ]):
        rise = t(f, 19+2*i, 27+2*i)
        catch = pulse(f, 19+2*i, 24+2*i, 26+2*i, 33+2*i)
        body = T(x, 3.025, z)@Y(-x*5)
        child(who, body, reaction(f,i), turn=-x*2.6+4*sin(.17*f+i)*(1-rise),
              nod=2-14*rise-5*catch+sin(.23*f+i),
              roll=2*sin(.14*f+i)+(1-2*(i%2))*4*catch,
              arms=(6+9*catch, 10-7*rise), out=(3+6*catch,4+4*catch))

    # The camera is physically between Jax and the class in the reaction insert.
    if f < 20 or f >= 40:
        body, feet, leg = school_pose(f)
        lead = 18*t(f, 9, 19) + 17*t(f, 38, 43) - 35*t(f, 43, 51)
        lift = t(f, 0, 16)
        student('j', body, jax_face(f), feet=feet, leg=leg, turn=lead,
                nod=12-16*lift+16*t(f,42,51)-3*t(f,51,54),
                roll=-7+4*lift+7*sin(pi*t(f,40,52)),
                bends={0:(23+22*lift-26*t(f,40,51), 20, 10),
                       1:(5-leg, 15, 7+13*sin(pi*t(f,40,53)))})
    if f < 20:
        q = t(f,0,20)
        lens(camera, (.13+.14*q,4.24,7.4), 2.88-.26*q, 5+13*q, 10-7*q, -2+2*q, .79)
    elif f < 40:
        q = t(f,20,40)
        lens(camera, (0,2.36+.14*q,0), 5.81-1.82*q, -2+4*q, 7-5*q, 0, .94)
    else:
        q = t(f,40,54)
        lens(camera, (.59*(1-q),3.28,7.1), 4.86+1.03*q, 174+12*q, -8+4*q, -4*q, 1.24)

def dais(f):
    # Keep the original stairs and portal. For the side view the stone plinth
    # floats in open space, with a clear line of sight along its near edge.
    if f < 246:
        court(150 if 92 <= f < 142 else 114 + .12*(f-54))
        # Extend the floor to the underside of the shoes beside the raised carpet.
        for side in (-1,1):
            box(T(6.10*side,-.10,19.75),4.74,.20,26.5,'211928')
        if not 92 <= f < 142:
            # Sunrise behind the rings silhouettes the crown and shoulders.
            lit(T(0,8.27,-2.21),10.07,14.51,.025,'fff9e7')
        if 92 <= f < 142:
            engine.queue[:] = [item for item in engine.queue
                               if item[0] is not engine.meshes['starsphere']]
        return
    firmament()

    box(T(0,-.39,11), 17,.77,40,'160f24')
    box(T(0,-.075,18.5), 7.45,.15,25,'b71735')
    for side in (-1,1):
        lit(T(3.56*side,.01,18.5),.11,.025,25,'ffbd52')
        lit(T(8.4*side,-.25,11),.09,.065,40,'ffc561')
    for k in range(6):
        z = 6.5-k*.76
        box(T(0,.15+.35*k,z-6), 15,.35,12,'49213b')
        box(T(0,.338+.35*k,z-6), 7.45,.026,12.03,'c91a3e')
        lit(T(0,.285+.35*k,z+.01),14.98,.055,.035,'ffc361')
    for width, color in [(10.7,'ff942b'),(9.5,'ffdf84'),(8.5,'fff8d2')]:
        lit(T(0,8,-2.2+.05*(11-width)), width,14,.04,color)
    for side in (-1,1):
        box(T(5.72*side,8,-2.45),.7,15.2,.88,'b77627')
    box(T(0,15.39,-2.45),12,.58,1,'efab43')

def royal_cast(f):
    proud = t(f,146,171)
    scan = t(f,78,114)-t(f,136,164)
    nod = pulse(f,164,176,180,193)
    body = T(0,5.13,.46)@Y(6-13*scan-10*proud)@X(-2*proud)
    tilt = pulse(f,143,154,166,181)
    head = student('j',body,jax_face(f),nod=2-11*proud+7*nod+1.3*sin(.15*f),
                   turn=7-19*scan+6*proud-10*tilt,roll=-5*proud-6*tilt,
                   bends={0:(9-16*proud,14+8*nod,11+4*proud),
                          1:(10-28*proud,17+59*proud,12+15*proud+4*nod)})
    crown(head)
    for side, who in [(-1,'a'),(1,'b')]:
        planted = t(f,197+3*side,205+3*side)
        guard = T(side*4.48,5.13,.45)@Y(-side*13)
        hand = int(side>0)
        hold = arm(guard,hand,92-18*planted,5)
        first = len(engine.queue)
        person(who,guard,panel(38),turn=-side*(6+5*scan),nod=3+8*planted,
               arm_pose={hand:hold})
        # Keep the staff in the palm and land the tip on the top stair.
        grip = pt(hold,0,-.78,0)
        staff = T(grip[0],2.103+3.715+.46*(1-planted),grip[2])
        cyl(staff,.135,7.43,.135,'ae7134')
        lit(staff@T(0,3.9,0)@Z(45),.57,.57,.17,'fff2bf')
        for k in (-1,1):
            box(guard@T(k*1.5,1,0),1.22,.37,1.27,'ffb53c')
        box(guard@T(0,.22,.56)@Z(45),.85,.85,.1,'d78833')
        box(guard@T(0,.22,.62)@Z(45),.41,.41,.08,'b32441')
        # Reduce the size of the whole group about a fixed point on the dais.
        base = (side*4.48,2.103,.45)
        scale = T(*base)@S(.79)@T(*(-np.asarray(base)))
        for idx in range(first,len(engine.queue)):
            mesh,buf,*attrs = engine.queue[idx]
            mat = np.frombuffer(buf,dtype='f').reshape(4,4).T
            engine.queue[idx] = (mesh,(scale@mat).T.tobytes(),*attrs)
    for row in range(5):
        for side in (-1,1):
            who = ['n','lead_f','k','lead_m'][(row+(1-side))%4]
            start = 83+row*9+3*side
            bow = t(f,start,start+16)
            root = T(side*(4.86+.22*(row%2)),3.026,8.9+4.28*row)@Y(180+side*25)
            lean = root@T(0,-1,0)@X(48*bow)@T(0,1,0)
            legs = [root@T(k*.5,-2,0) for k in (-1,1)]
            child(who,lean,panel(70 if bow>.54 else 23),feet=legs,anchor=root,
                    nod=-14+37*t(f,start-3,start+9)+1.4*sin(row+.11*f),
                    arms=(8-38*bow,22-47*bow),out=(8,10))

def coronation(f):
    dais(f)
    royal_cast(f)
    for i in range(95):
        lit(T(11*sin(i*37+.006*f), (31.5*i-.027*f)%16, 9+12*cos(i*31))@Z(3*f+i),
            .047,.073,.024,'ffdead')
    if f < 92:
        q = t(f,54,92)
        lens(camera,(0,5.47,.52),8.98+6.28*q,-6+9*q,-12+6*q,12-5*q,.80)
    elif f < 142:
        q = t(f,92,142)
        lens(camera,(0,3.60,8+3*q),13.95+1.2*q,172+17*q,15+14*q,3-4*q,.76)
    elif f < 182:
        q = t(f,142,182)
        lens(camera,(0,6.27,.46),4.65-.53*q,-13+14*q,-16+7*q,-11+5*q,.63)
    elif f < 200:
        q = t(f,182,200)
        lens(camera,(0,5.26,.46),6.6+1.65*q,3-6*q,-12+3*q,-9+5*q,.78)
    elif f < 217:
        q = t(f,200,217)
        lens(camera,(0,5.15,1.35),14.54+.85*q,-2+4*q,-5+3*q,0,.81)
    elif f < 246:
        q = t(f,217,246)
        lens(camera,(0,4.26,3.11),15.5+4.3*q,3-6*q,-10+2*q,1-2*q,1.05)
    else:
        q = t(f,246,297)
        lens(camera,(0,6.2,11.8),43-4*q,-69-15*q,1+1*q,2-4*q,1.16)

    # Sky stays behind all geometry on the long pullback and lateral shot.
    if f >= 217:
        engine.queue[:] = [item for item in engine.queue
                           if item[0] is not engine.meshes['starsphere']]
        draw('starsphere', T(*engine.eye)@Y(.025*f)@S(48), 'ffffff', 'dusk', 1, False)


@lru_cache(None)
def lettering(width):
    height = int(width*.38)
    strip = Image.new('RGBA',(width,height))
    pen = ImageDraw.Draw(strip)
    lines = ('POV: How it feels to finally', 'become a 6th grader in', 'elementary school.')
    for i,line in enumerate(lines):
        size = round(width*.055)
        while pen.textlength(line,font(size)) > width*.88:
            size -= 1
        pen.text((width//2,int(width*(.18+.06*i))),line,anchor='mm',font=font(size),
                 fill='#fffaf1',stroke_fill='#130f1a',stroke_width=max(1,round(width*.004)))
    return np.array(strip)

@lru_cache(None)
def vignette(width,height):
    y,x = np.ogrid[-1:1:complex(height),-1:1:complex(width)]
    return (1-.25*(x*x+.7*y*y)**1.6).astype('f')[:,:,None]

def frame(f):
    if not 0 <= f < END:
        raise ValueError(f)
    reset()
    if f < 54:
        classroom(f)
    else:
        coronation(f)
    im = photograph(f, render)
    height,width = im.shape[:2]
    if f in (92,93,142,143):
        span = max(3,int(width*(.07 if f in (92,142) else .025))|1)
        im = cv2.blur(im,(span,1))
    im = (im*vignette(width,height)).astype(np.uint8)
    im = print_grade(im,f)
    strip = lettering(width)
    alpha = strip[:,:,3:].astype('f')/255
    top = im[:len(strip)]
    top[:] = top*(1-alpha)+strip[:,:,:3]*alpha
    return im
