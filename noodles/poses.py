"""Portrait camera and physical staging for the school food fair."""
from math import sin,cos,pi,exp
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
import stage, engine
from art import font
from engine import T,Y,Z,X,S,box,ball,cyl,draw,texture
from library import friends

STILLS=(20,47,112,182,242,314,403,532,622,687,803)
WHITE='fff4db'
RED='c42725'
TEAL='125061'
curves=[]
engine.lathe('dish',[(0,-.06,0,-1),(.57,-.06,0,-1),(.84,.06,.55,-.83),(.86,.1,1,0),(.84,.14,.4,1),(.79,.14,0,1),(.56,.025,-.35,1),(0,.025,0,1)],64)

def ramp(f,a,b):
    k=max(0,min(1,(f-a)/(b-a)))
    return k*k*(3-2*k)

def blend(a,b,t):
    return (1-t)*np.array(a)+t*np.array(b)

def loc(m,x=0,y=0,z=0):
    return (m@T(x,y,z))[:3,3]

def arm(body,s,target):
    shoulder=loc(body,s*1.5,.58)
    axis=engine.unit(shoulder-target)
    side=engine.unit(np.cross(axis,[0,0,1] if abs(axis[2])<.94 else [1,0,0]))
    mat=T(*shoulder)
    mat[:3,:3]=np.column_stack((side,axis,np.cross(side,axis)))
    return mat@T(0,-.58)

def actor(who,body,panel,reach=None,**kw):
    name='Misc%04d'%panel
    if 'face'+name not in engine.texs:
        texture('face'+name,Image.open(Path(__file__).parent/'Misc'/f'texture.{panel:04d}.png'))
    poses={int(s==1):arm(body,s,np.array(target)) for s,target in (reach or {}).items()}
    return stage.actor(who,body,name,sit=False,arm_pose=poses,**kw)

def camera(xyz,at,width,roll=0,stop=1.4):
    return dict(eye=xyz,target=at,lens=36*float(np.linalg.norm(np.subtract(xyz,at)))/width,roll=roll,stop=stop)

def sign(m,w,h,label,bg,ink=WHITE):
    key='sign'+label
    if key not in engine.texs:
        im=Image.new('RGB',(1024,round(1024*h/w)),'#'+bg)
        pen=ImageDraw.Draw(im)
        pen.rounded_rectangle((10,10,1014,im.height-10),26,outline='#'+ink,width=5)
        size=min(int(im.height*.64),int(92500/font(100).getlength(label)))
        pen.text((512,im.height*.47),label,anchor='mm',font=font(size),fill='#'+ink)
        texture(key,im)
    box(m,w,h,.055,'ffffff',key)

def dish(m):
    draw('dish',m,'fff7e1')
    cyl(m@T(0,.085,0),1.721,.037,1.721,'177a87')

def pasta(m,squash=0,tail=0,time=0):
    # A tangled core, individually wound strands and loose ends that lag on landing.
    spread=1+.14*squash
    mound=m@S(spread,1-.33*squash,spread)
    ball(mound@T(0,.15,0),1.21,.43,1.12,'db5520')
    for j in range(17):
        pts=[]
        for t in np.linspace(0,1,44):
            a=j*2.39+t*pi*2.25
            r=.61-j*.021+.047*cos(5*a+j)
            x=r*cos(a)
            z=r*sin(a)
            y=.08+j*.022+.052*sin(4*a+j*3)+.06*t
            if j in (0,1,2,3,4,5) and tail:
                k=ramp(t,.55,1)
                side=(-1 if j%2 else 1)
                x,y,z=blend((x,y,z),(side*(.75-.073*j+.052*sin(t*20+j+time)),.07-(.62+.15*j)*tail*k,.35+j*.096),k*tail)
            pts.append(loc(mound,x,y,z).tolist())
        curves.append((('ffbc39','ec6924','ffdc70','f2922f')[j%4],.044,pts))
    for i in range(12):
        x=.44*cos(i*2.4)
        z=.44*sin(i*2.4)
        ball(mound@T(x,.32+.06*cos(i),z)@Y(i*37),.19,.145,.27,'bf2b15' if i%3 else '65a527')
    for x,z in [(-.23,.09),(.19,-.16),(.14,.30)]:
        ball(mound@T(x,.46,z),.33,.33,.33,'a32d16')

def fair():
    box(T(0,-.12,1),70,.23,65,'e0bf99')
    for i in range(-5,6):
        box(T(i*3,0,0),.04,.01,32,'b78867')
        box(T(0,0,i*3),33,.01,.04,'b78867')
    for z in (-12,19):
        box(T(0,6,z),62,12,.6,'ffdd9e')
        for i in range(-6,7):
            x=i*4.1
            box(T(x,5,z+.4),3.35,8,.3,TEAL)
            for a in [-.76,.76]:
                for b in [3.1,6.9]:
                    box(T(x+a,b,z+.56),1.41,3.56,.1,'76b0ba')
            box(T(x,1,z+.64),3.55,.24,.5,WHITE)
        box(T(0,9.5,z+.3),61,.35,1.5,RED)
    for x in (-12,12):
        box(T(x,5,0),.3,10,45,'e69566')
    for i in range(-7,8):
        x=i*1.36
        y=7.7+.023*x*x
        m=T(x,y,-5)
        cyl(m,.036,2,.036,'734536')
        ball(m@T(0,-1,0),.85,1.05,.85,'fa4e25' if i%2 else 'ffbd32')
        for s in (-1,1):
            cyl(m@T(0,-1+s*.49,0),.35,.12,.35,'832925')
    for x in (-5.24,5.24):
        box(T(x,4.3,-.8),.26,8.6,.28,'9d4925')
        box(T(x,4,-4),.3,8,.3,'80381e')
    for i in range(-7,8):
        m=T(i*.76,8,-.65)
        c=RED if i%2 else WHITE
        box(m@X(7),.763,.12,3.6,c)
        box(m@T(0,-.48,1.78),.762,.61,.13,c)
        ball(m@T(0,-.76,1.78),.758,.47,.13,c)
    box(T(0,1.16,1.96),10.8,2.32,1.98,TEAL)
    for i in range(-17,18):
        box(T(i*.305,1.1,2.96),.27,2.1,.05,'187480')
    box(T(0,2.32,1.95),11,.16,2.15,'894322')
    for i in range(6):
        box(T(0,2.445,1.04+i*.366),11,.104,.359,('e7a660','e2a057','e7ad6f')[i%3])
    sign(T(0,1.37,3.04),5.48,1.22,"JAX'S NOODLES",RED)
    for x in (-4.3,4.4):
        for i in range(6):dish(T(x,2.575+.09*i,1.93)@S(.83))
    for i in range(2):
        m=T(-3.22+i*.48,2.5,2.23)
        c='ffd54a' if i else 'bd2816'
        cyl(m@T(0,.42),.41,.82,.41,c)
        cyl(m@T(0,.43),.417,.38,.417,WHITE)
        cyl(m@T(0,.86),.38,.1,.38,c)
        cyl(m@T(0,1),.12,.25,.12,c)
    for x in (-3.85,3.85):
        box(T(x,1.35,-3.52),3.6,2.7,1.3,'964f2c')
        for i in range(5):
            cyl(T(x-.95+i*.48,3.07,-3.52),.4,.7,.4,('ac3418','eeb043','78a229')[i%3])
    box(T(0,.28,-1.58),10,.56,1.92,'ae6642')

def hook(f):
    hit=ramp(f,-1,7)
    drop=ramp(f,14,20)
    recover=ramp(f,21,36)
    after=ramp(f,41,72)
    dx=-.21+.52*hit-.19*recover
    j=T(dx,3-.26*hit-.28*drop+.31*recover,0)@Z(-9*hit+6*recover)@X(5*hit+8*drop-11*recover)
    lift=ramp(f,2,13)
    flip=ramp(f,9,17)
    show=ramp(f,24,47)
    plate=blend((1.16,4.01,1.39),(1.45,6.04,.21),lift)+np.array([.66,-1.4,.54])*show
    platter=T(*plate)@Z(111*flip-127*show)@X(-52*show)
    jax_face=46 if f<2 else 102 if f<9 else 23 if f<16 else 51 if f<25 else 18 if f<43 else 22 if f<62 else 75
    left=blend((-1.72,3.0,1.24),(-1.02,2.5,1.36),hit)
    right=blend((1.16,3.8,1.38),(2.35,2.69,1.32),ramp(f,2,14))
    head=actor('j',j,jax_face,{-1:left,1:right},nod=-22*ramp(f,5,12)+25*drop+5*after,
               turn=15*ramp(f,2,10)-23*drop+14*after,roll=6*recover,leg=14*hit-12*recover)
    jerk=ramp(f,1,6)-ramp(f,7,19)
    laugh=sin(.42*f)*ramp(f,25,35)
    zig=T(-2.49+.4*jerk,3.53+.05*laugh,-1.4)@Y(32)@X(11*jerk+3* laugh)
    push=blend(loc(j,-1.5,.64,-.47),(-2.38,2.62,.24),ramp(f,8,22))
    actor('b',zig,95 if f<20 else 58,{1:push},turn=6,nod=5+6*laugh,arms=(13,0))
    mimi=T(2.46-.15*lift+.38*show,3.55+.13*lift,-.92)@Y(-26)@X(8*(1-lift))
    actor('a',mimi,95 if f<19 else 59,{-1:loc(platter,.71,-.09,0)},turn=-5+19*show,nod=9-15*lift+17*show,arms=(0,21+22*show))
    dish(platter)
    # Release in world space, then settle relative to the moving hair.
    leave=ramp(f,10,17)
    crown=head@T(0,.85,-.03)
    attach=loc(crown)
    center=blend(loc(platter,0,.09,0),attach,leave)
    center[1]+=.29*sin(pi*leave)
    pose=T(*center)@Z(22*sin(pi*leave)-4*drop)@X(10*drop-8*recover)
    pasta(pose,exp(-((f-19)/3.1)**2),ramp(f,16,29),f*.28)
    for i in range(17):
        t=(f-16-i%3)/30
        if 0<t<.79:
            a=i*2.4
            p=(.55+2.2*t)*cos(a),5.22+(1.9+i%5*.73)*t-11*t*t,(.73+2.5*t)*sin(a)+.26
            ball(T(*p)@Z(45*cos(a)),.092,.17,.108,'cf3214' if i%3 else 'fbac35')
    if f>=24:
        ball(j@T(.51,.83,.53),.34,.2,.04,'b73016')
    punch=exp(-((f-19)/4)**2)
    close=ramp(f,26,58)
    return camera((.14,4.99-.36*hit,10.6),(.13,4.24-.21*drop+.1*recover,.03),6.79-.42*punch-3.45*close,-3.4*jerk+2*punch,1.05)

def frame(f):
    curves.clear()
    fair()
    cam=hook(f) if f<75 else later(f)
    return dict(camera=cam,curves=curves.copy())
