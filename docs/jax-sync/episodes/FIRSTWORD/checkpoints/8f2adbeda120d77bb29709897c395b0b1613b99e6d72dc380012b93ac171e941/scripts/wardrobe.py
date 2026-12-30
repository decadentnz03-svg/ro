from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json, random, math
import numpy as np
R=Path(__file__).resolve().parents[1]
N=256
config=json.load(open(R/'recovery_scripts/cast_config.json'))
out=R/'preflight/wardrobe';out.mkdir(parents=True,exist_ok=True)
old=Image.open(R/'inputs/Agent3-FIRSTWORD-Cast-I-final-preflight.png').convert('RGB')
# Only original already-approved 2D wardrobe print. No photo background baked into materials.
front=old.crop((1272,521,1323,579)).convert('RGBA')
fa=np.asarray(front).copy(); fa[:,:,3]=((fa[:,:,:3].max(2)>70)*255).astype('uint8')
front=Image.fromarray(fa)
rear=old.crop((1249,1760,1332,1836)).convert('RGB')
def rgb(c): return tuple(int(c[i:i+2],16) for i in (0,2,4))
def col(h): return '#'+h
def fabric(c,amp=2,plaid=False,pin=False,floral=False):
    a=np.array(rgb(c))[None,None,:]
    y,x=np.indices((N,N))
    f=((x%4==0)+(y%5==0))*amp-amp*.7
    if plaid:
        f=f+np.where(x%36<8,19,0)+np.where(y%36<8,17,0)+np.where(x%36<2,-17,0)+np.where(y%36<2,-17,0)
    if pin:f=f+np.where(x%14<2,11,0)
    im=Image.fromarray(np.uint8(np.clip(a+f[:,:,None],0,255)),'RGB')
    if floral:
        d=ImageDraw.Draw(im);g=random.Random(145)
        for _ in range(65):
            x,y=g.randrange(256),g.randrange(256);r=g.randrange(3,8)
            cc=g.choice(['#8f6a9d','#aa758f','#58768d','#ddd4ce'])
            for dx,dy in [(r,0),(-r,0),(0,r),(0,-r)]:d.ellipse((x+dx-r*.65,y+dy-r*.65,x+dx+r*.65,y+dy+r*.65),fill=cc)
    return im
styles={
  'blackzip':('28292c','26272a'), 'cyanmom':('92c5da','f2f0e8'),
  'madshirt':('252526','252526'),'plaidneighbor':('403e3d','3b3c3e'),
  'whiteblue':('e8edf1','1478b1'),'brteal':('258b87','28373f'),
  'redplaid':('87343f','cec9d4'),'indialavender':('b6a6d6','e6eff1'),
  'redwhite':('a73631','eee7e2'),'bluewine':('355b89','6a3047'),
  'pinkrabbit':('edc9d0','e4eeee'),'navyfloral':('2e2c48','b8b7c4'),
  'suit':('252527','24262b'),'customerblue':('e1eef1','2269a5'),
  'purple':('815c9c','b7a7c2'),'darkfloral':('342c40','d3d1cd')
}
parts=['Torso','Left Arm','Right Arm','Left Leg','Right Leg']
faces=['front','back','left','right','top','bottom']
def tile(role,part,side):
    c=config[role];s=c['outfit'];leg='Leg' in part;arm='Arm' in part;torso=part=='Torso'
    top,pant=styles[s]; base=pant if leg else top
    im=fabric(base,amp=3 if s=='cyanmom' else 1,plaid=(s=='plaidneighbor' and not leg) or s=='redplaid' or (leg and s=='navyfloral'),pin=s=='plaidneighbor' and leg,floral=('floral' in s and not leg))
    d=ImageDraw.Draw(im)
    if s=='blackzip':
        if torso and side=='front':d.line((128,1,128,255),fill='#52595d',width=3);d.rectangle((126,5,130,18),fill='#6a6f70')
        if arm and side!='top':d.rectangle((0,224,N,255),fill=col(c['skin']))
    elif s=='cyanmom':
        if torso and side=='front':d.arc((88,-30,168,43),0,180,fill='#e9e3d8',width=13)
        if arm and side!='top':d.rectangle((0,204,N,255),fill='#eee7da')
        if leg and side not in ('top','bottom'):
            d.rectangle((0,0,N,48),fill='#92c5da');d.rectangle((0,173,N,255),fill='#afd4e3')
            if side=='front':d.line((0,246,57,226,125,246,196,226,255,246),fill='#85b3c5',width=4)
        if leg and side=='bottom':d.rectangle((0,0,N,N),fill='#afd4e3')
    elif s=='madshirt':
        if arm and side!='top':d.rectangle((0,104,N,255),fill=col(c['skin']))
        if torso and side=='front':
            p=front.resize((118,137),Image.Resampling.LANCZOS);im.paste(p,(69,58),p)
        if torso and side=='back':im.paste(rear.resize((201,187),Image.Resampling.LANCZOS),(27,34))
    elif s=='plaidneighbor':
        if arm and side!='top':d.rectangle((0,222,N,239),fill=col(c['skin']));d.rectangle((0,240,N,255),fill='#e7e3df')
        if torso and side=='front':
            d.polygon([(79,0),(177,0),(147,77),(128,102),(109,77)],fill='#e8e5e0')
            d.polygon([(118,10),(138,10),(144,82),(128,108),(112,82)],fill='#27262a')
    elif s=='suit':
        if torso and side=='front':
            d.polygon([(70,0),(186,0),(145,108),(128,173),(111,108)],fill='#f0eeee')
            d.polygon([(116,6),(140,6),(135,20),(144,118),(128,139),(112,118),(121,20)],fill='#39323b')
            for y in (184,220):d.ellipse((124,y,132,y+8),fill='#8f8f90')
        if arm and side!='top':d.rectangle((0,221,N,232),fill='#f0eeed');d.rectangle((0,233,N,255),fill=col(c['skin']))
    elif s in ['whiteblue','customerblue']:
        if torso and side=='front':
            d.rectangle((13,0,44,255),fill='#3988bc');d.rectangle((211,0,242,255),fill='#3988bc');d.rectangle((44,85,211,255),fill='#518fbc')
        if arm and side!='top':d.rectangle((0,145,N,255),fill=col(c['skin']))
    elif s=='pinkrabbit':
        if torso and side=='front':
            d.ellipse((98,75,158,135),fill='#ececec');d.ellipse((102,50,121,98),fill='#ececec');d.ellipse((136,50,154,98),fill='#ececec');d.ellipse((114,100,119,105),fill='#383035');d.ellipse((138,100,143,105),fill='#383035')
        if arm and side!='top':d.rectangle((0,191,N,255),fill=col(c['skin']))
    elif s=='indialavender':
        if leg and side!='top':d.rectangle((0,0,N,58),fill='#91bcc5')
        if arm and side!='top':d.rectangle((0,175,N,255),fill=col(c['skin']))
    elif s=='bluewine':
        if arm and side!='top':d.rectangle((0,85,N,113),fill='#9fc8e0');d.rectangle((0,196,N,255),fill=col(c['skin']))
    elif s=='brteal' and leg and side!='top':
        d.rectangle((0,175,N,189),fill='#6c5245')
    elif arm and side!='top':d.rectangle((0,162,N,255),fill=col(c['skin']))
    return im
for role in config:
 if role=='Dad':continue
 for part in parts:
    im=Image.new('RGB',(3*N,2*N))
    for j,side in enumerate(faces):im.paste(tile(role,part,side),((j%3)*N,(j//3)*N))
    im.save(out/(role+'-'+part.replace(' ','_')+'.png'))
print(len(list(out.glob('*.png'))))
