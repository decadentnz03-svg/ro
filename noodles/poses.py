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
    side=engine.unit(body[:3,0]-axis*np.dot(body[:3,0],axis))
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
    spread=1+.20*squash+.12*tail
    mound=m@S(spread,1-.39*squash-.42*tail,spread)
    ball(mound@T(0,.15,0),1.21,.43,1.12,'db5520')
    for j in range(17):
        pts=[]
        for t in np.linspace(0,1,44):
            a=j*2.39+t*pi*2.25
            r=.61-j*.021+.047*cos(5*a+j)+.084*tail*sin(3*a+j)
            x=r*cos(a)
            z=r*sin(a)
            y=.08+j*.022+.052*sin(4*a+j*3)+.06*t
            if j in (0,1,2,3,4,5) and tail:
                k=ramp(t,.55,1)
                side=(-1 if j%2 else 1)
                x,y,z=blend((x,y,z),(side*(.67-.032*j+.094*sin(t*16+j+.25*time)),.08-(1.34+.22*j)*tail*k,.38+j*.057),k*tail)
            pts.append(loc(mound,x,y,z).tolist())
        curves.append((('ffbc39','ec6924','ffdc70','f2922f')[j%4],.044,pts))
    if tail>.01:
        for j in range(7):
            a=j*1.55
            pts=[]
            for t in np.linspace(0,1,30):
                k=t*tail
                x=(.34+.46*k)*cos(a+.32*sin(pi*t+.19*time))
                z=(.42+.45*k)*sin(a+.32*sin(pi*t+.19*time))
                y=.27-.43*k-.39*k*k
                pts.append(loc(m,x,y,z).tolist())
            curves.append(('fc8b18' if j%2 else 'd23b0a',.045,pts))
        for x,z in [(-.43,.59),(.48,.57),(.72,.12)]:
            ball(m@T(x,-.12*tail,z)@Z(39*x),.145*tail,(.37+.12*sin(11*x))*tail,.105*tail,'d33a0d')
    if tail:
        for i in (0,2,5,8,10):
            a=i*2.4
            b=min(1,tail*1.3)
            ball(m@T(.57*cos(a),.19,.58*sin(a))@Z(13*i),.24*b,.16*b,.23*b,'c3280d')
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
        offset=1 if z<0 else -1
        box(T(0,6,z),62,12,.6,'ffdd9e')
        for i in range(-6,7):
            x=i*4.1
            box(T(x,5,z+.4*offset),3.35,8,.3,TEAL)
            for a in [-.76,.76]:
                for b in [3.1,6.9]:
                    box(T(x+a,b,z+.56*offset),1.41,3.56,.1,'76b0ba')
            box(T(x,1,z+.64*offset),3.55,.24,.5,WHITE)
        box(T(0,9.5,z+.3*offset),61,.35,1.5,RED)
    for x in (-12,12):
        box(T(x,8,0),.3,16,45,'f8c38c')
        for z in range(-12,20,4):
            for h in (4.9,11.5):
                box(T(x*.976,h,z),.29,4.74,3.33,TEAL)
                for d in (-1,1):
                    box(T(x*.962,h,z+d*.78),.15,4.43,1.42,'8ac7d2')
                box(T(x*.96,h-2.45,z),.56,.15,3.42,WHITE)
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
    for i in range(14):
        m=T(-8.45+i*1.3,7+.037*(i-6.5)**2,13.5)
        cyl(m@T(0,.64),.03,1.36,.03,'5e3327')
        ball(m,.74,.95,.74,RED if i%2 else 'ffb32f')
    box(T(0,1.16,1.96),10.8,2.32,1.98,TEAL)
    for i in range(-17,18):
        box(T(i*.305,1.1,2.96),.27,2.1,.05,'187480')
    box(T(0,2.32,1.95),11,.16,2.15,'894322')
    for i in range(6):
        box(T(0,2.445,1.04+i*.366),11,.104,.359,('e7a660','e2a057','e7ad6f')[i%3])
    sign(T(0,1.37,3.04),4.46,1.09,"JAX'S NOODLES",RED)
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
    dx=-.32+.70*hit-.29*recover
    breath=ramp(f,43,50)*sin((f-43)*.49)*exp(-max(0,f-50)/17)
    j=T(dx,3-.29*hit-.35*drop+.41*recover+.042*breath,0)@Z(-11*hit+9*recover)@X(5*hit+8*drop-11*recover)
    lift=ramp(f,1,11)
    flip=ramp(f,9,17)
    show=ramp(f,24,47)
    plate=blend((1.16,4.01,1.39),(1.53,5.92,.21),lift)+np.array([.66,-1.4,.54])*show
    plate[0]+=.46*exp(-((f-4)/2.5)**2)
    plate[2]+=.48*ramp(f,1,5)*(1-ramp(f,5,10))
    platter=T(*plate)@Z(116*flip-132*show)@X(-52*show)
    jax_face=46 if f<2 else 102 if f<9 else 23 if f<16 else 51 if f<25 else 18 if f<43 else 22 if f<62 else 75
    left=blend((-1.72,3.0,1.24),(-1.02,2.5,1.36),hit)
    right=blend((1.16,3.8,1.38),(2.35,2.69,1.32),ramp(f,2,14))
    head=actor('j',j,jax_face,{-1:left,1:right},nod=-22*ramp(f,5,12)+25*drop+9*after+1.8*breath,
               turn=15*ramp(f,2,10)-23*drop+14*after,roll=6*recover-7*after,leg=14*hit-12*recover)
    jerk=ramp(f,1,6)-ramp(f,7,19)
    laugh=sin(.42*f)*ramp(f,25,35)
    zig=T(-2.49+.4*jerk,3.53+.05*laugh,-1.05)@Y(32)@X(11*jerk+3* laugh)
    push=blend(loc(j,-1.5,.64,-.47),(-2.38,2.62,.24),ramp(f,8,22))
    actor('b',zig,95 if f<20 else 58,{1:push},turn=6,nod=5+6*laugh,arms=(13,0))
    mimi=T(2.74-.08*lift+.28*show,3.56+.36*lift-.35*show,.12)@Y(-10)@X(6*(1-lift))
    grip=loc(platter,.51-.91*flip,-.13,-.05)
    swivel=arm(mimi,-1,grip)
    correction=loc(swivel,0,-.86,0)-grip
    platter=T(*(correction*.84))@platter
    actor('a',mimi,95 if f<19 else 59,{-1:grip},turn=-5+19*show,nod=9-15*lift+17*show,arms=(0,21+22*show))
    dish(platter)
    # Release in world space, then settle relative to the moving hair.
    leave=ramp(f,10,17)
    crown=head@T(0,.81,-.03)
    attach=loc(crown)
    center=blend(loc(platter,0,.09,0),attach,leave)
    center[1]+=.17*sin(pi*leave)
    pose=T(*center)@Z(22*sin(pi*leave)-4*drop)@X(10*drop-8*recover)
    pasta(pose,exp(-((f-19)/3.1)**2),ramp(f,16,27),f*.28)
    for strand in range(8):
        t=(f-16-strand%2)/30
        if 0<t<.72:
            w=(-1 if strand%2 else 1)
            x,y,z=attach.tolist()
            points=[]
            for v in np.linspace(0,1,18):
                u=max(0,t-v*.10)
                points.append((x+w*(.41+u*(2+strand*.34))+.059*sin(9*v),5.26+.17*v+u*(1+.4*strand)-13*u*u,z+.34+u*(1+strand%4)))
            curves.append(('ff9c1e' if strand%2 else 'cf3214',.031,points))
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
    return camera((.14,4.99-.51*hit,10.6),(.13,4.13-.32*drop+.22*recover,.03),6.57-1.15*punch-3.55*close,-3.4*jerk+2*punch,1.05)

def frame(f):
    curves.clear()
    fair()
    cam=hook(f) if f<75 else later(f)
    return dict(camera=cam,curves=curves.copy())

def counter_jax(panel,nod,turn,reach,lean=0,roll=0,dirty=False):
    body=T(0,3,0)@X(lean)
    head=actor('j',body,panel,reach,nod=nod,turn=turn,roll=roll)
    ball(body@T(.51,.83,.53),.34,.2,.04,'b73016')
    if dirty:
        pasta(head@T(0,.84,0),.4,1,6)
    return head

def waiting(who,x,z,angle,panel,scale=.74,**kw):
    return actor(who,T(x,0,z)@Y(angle)@S(scale)@T(0,3,0),panel,**kw)

def recipe_screen(subscribe):
    from art import screen
    key='lesson' if subscribe else 'counter'
    if subscribe:
        im=Image.new('RGB',(540,1040),'#142739')
    else:
        im=engine.captured_images[screen('Jax',1042307,'stats')].copy()
    p=ImageDraw.Draw(im)
    def card(x,y,w,h):
        p.rounded_rectangle((x,y,x+w,y+h),radius=15,fill='#f59539')
        p.ellipse((x+w*.07,y+h*.30,x+w*.93,y+h*.80),'#fff4d3')
        for j in range(15):
            a=pi*j/7.5
            cx=x+w*(.5+.15*cos(a))
            cy=y+h*(.53+.11*sin(a))
            p.ellipse((cx-.14*w,cy-.09*h,cx+.14*w,cy+.09*h),outline=('#c6431c','#fcad12','#e85a14')[j%3],width=max(2,int(.017*w)))
        for x1,y1 in [(.4,.45),(.55,.5),(.33,.57)]:
            p.ellipse((x+x1*w,y+y1*h,x+(x1+.105)*w,y+(y1+.065)*h),'#b71a09')
        p.text((x+.5*w,y+.19*h),'NOODLES',font=font(int(w*.15)),fill='#70230e',anchor='mm')
    if subscribe:
        card(17,22,506,576)
        p.text((37,652),'Jax',font=font(57),fill='white',anchor='lm')
        p.text((37,722),'Twirl it like this!',font=font(37),fill='#ffe4af',anchor='lm')
        p.rounded_rectangle((33,788,507,917),61,'#ee3326')
        p.text((270,852),'Subscribe',font=font(55),fill='white',anchor='mm')
        p.ellipse((359,810,483,934),outline='#fff8ba',width=7)
        p.polygon([(416,864),(429,982),(459,946),(502,937)],fill='white',outline='black',width=5)
    else:
        p.rectangle((31,581,507,923),'#f9ecde')
        card(42,595,212,300)
        p.text((266,650),'Jax cooks',font=font(26),fill='#221623')
        p.text((266,694),'New recipes',font=font(23),fill='#80502b')
    texture(key,im)
    return key

def phone_closeup(subscribe):
    who='n' if subscribe else 'j'
    m=T(0,3,0)
    phone=T(0,3.52,1.51)@Y(180)@X(-10)@Z(-5 if subscribe else 5)
    first=len(engine.queue)
    actor(who,m,46,{-1:(-1.11,3.02,1.54),1:(1.11,3.02,1.54)},nod=17)
    # The phone camera replaces the owner's eyes. Exclude the owner's head and
    # chest in this subjective view, retaining both forearms and sleeve ends.
    offsets=(2,4) if who=='j' else (3,4,5,8,9,10)
    engine.queue[first:]=[engine.queue[first+i] for i in offsets]
    box(phone,1.32,2.48,.114,'151326')
    engine.flat(phone@T(0,0,.062),1.24,2.36,recipe_screen(subscribe))
    dish(T(-1.54,2.58,1.93))
    pasta(T(-1.54,2.67,1.93))
    return camera((-.04,4.19,-1.48),(0,3.59,1.52),2.17,stop=5)

def later(f):
    if f==112:
        counter_jax(22,10,-17,{-1:(-1.08,3.81,1.69),1:(1.2,2.5,1.4)},lean=5,dirty=True)
        actor('b',T(-2.95,3.56,-1.37)@Y(32),58,arms=(28,65),nod=-6)
        actor('a',T(2.95,3.56,-1.42)@Y(-48),59,arms=(27,36))
        return camera((1.18,5.02,6.8),(-.48,4.09,0),4.3,3)
    if f==182:
        counter_jax(71,12,26,{-1:(-1.24,2.66,1.44),1:(1.46,2.68,1.39)},dirty=True)
        actor('k',T(1.9,2.92,4.6)@Y(-159)@S(.963),45,{1:(.74,2.8,2.59)},nod=8)
        dish(T(-.46,2.575,2.22))
        box(T(.82,2.6,2.1)@Y(-14),1.03,.19,.72,'fffdeb')
        box(T(.82,2.705,2.1)@Y(-14),.72,.025,.75,'8ed7ce')
        return camera((-7.9,5.54,6.6),(.88,3.54,2.23),7.18)
    if f==242:
        counter_jax(114,-6,1,{-1:(-1.07,2.86,1.35),1:(1.07,2.86,1.35)},lean=7)
        sign(T(0,2.98,1.94),2.74,.88,"JAX'S NOODLES",RED)
        box(T(-2.25,2.59,1.92),1.03,.19,.72,'fff6df')
        for i in (-1,1):
            cyl(T(2.2+i*.09,2.58,1.98)@X(90),.072,1.36,.072,'82969b')
        return camera((.95,4.44,7.62),(0,3.74,.69),4.35,-3)
    if f==314:
        counter_jax(39,6,4,{-1:(-.94,2.95,1.32),1:(1.46,3.69,1.49)},lean=6)
        dish(T(0,2.575,1.94))
        pasta(T(0,2.63,1.94))
        for i in (-1,1):
            cyl(T(.71,3.83+i*.047,1.79)@Z(83),.093,1.59,.1,'657484')
        for j in range(5):
            curves.append(('ffb322' if j%2 else 'ffd34e',.035,[((.24-.14*t)*sin(t*(7+j*.38)+j)+.14*t,2.88+1.02*t,1.95+.14*cos(t*7+j)-.16*t) for t in np.linspace(0,1,28)]))
        return camera((-.95,4.68,6.71),(.24,3.78,1.18),3.73,-5)
    if f==403:
        actor('k',T(.33,3,4.52)@Y(176),59,{-1:(1.86,3.5,3.06)},arms=(0,141),out=(0,19),turn=6,roll=6)
        dish(T(.26,2.58,2.09))
        pasta(T(.26,2.67,2.09))
        for i in (-1,1):
            cyl(T(1.17,3.81+i*.052,3.52)@Z(74)@X(-5),.055,1.33,.057,'863320')
        waiting('lead_f',-2.35,7.64,158,23)
        waiting('lead_m',1.97,8.8,-137,46)
        return camera((.58,4.93,-2.1),(.24,3.89,4.61),5.25,-3)
    if f==532:
        counter_jax(59,9,19,{-1:(-1.14,2.9,1.64),1:(1.02,3.2,1.65)},lean=9)
        for i in (-1,0,1):
            dish(T(i*1.81,2.58,2.14))
            if i<1: pasta(T(i*1.81,2.68,2.14))
        actor('k',T(2.64,3,4.47)@Y(-137),46,{1:(1.6,3.67,3.4)})
        stage.phone(T(1.67,3.97,3.4)@Y(-140),mode='off',w=.65)
        waiting('lead_f',-.75,4.69,169,2,.8,arms=(48,39))
        waiting('lead_m',-.47,7.02,168,46,.79)
        waiting('n',-.95,9.32,168,58,.81)
        waiting('d',-.66,11.8,166,46,.76)
        return camera((-11.02,10.01,8.4),(-.14,2.57,4.62),14.05,stop=3)
    if f in (622,687):
        return phone_closeup(f==622)
    counter_jax(46,6,20,{-1:(-1.21,3.22,1.38),1:(1.05,2.9,1.41)})
    dish(T(.44,2.59,2.11))
    pasta(T(.44,2.68,2.11))
    waiting('lead_m',.38,4.38,-161,2,.74,arms=(56,64))
    waiting('lead_f',.72,6.79,-160,46,.74)
    actor('b',T(2.35,3,9.11)@Y(-83),23,turn=41,leg=16)
    actor('a',T(2.34,3,11.76)@Y(-80),114,{-1:(2.23,3.42,9.65)},turn=-41)
    for z in (5.6,8.23):
        box(T(.91,.021,z),3,.034,.14,'ef4528')
    return camera((-11.35,9.87,8.4),(.56,2.64,5.88),16.65,stop=3)
