"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Recovery wardrobe only. Original R6 geometry/UVs are never edited here."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib,numpy as np,random
E=Path(__file__).resolve().parents[1]; P=E/'preflight'; R=E/'repo'
A=P/'wardrobe'; A.mkdir(exist_ok=True)
def role(skin,top,bottom,hair,face,anchors,kind='basic'):
 return dict(skin=skin,top=top,bottom=bottom,hair=hair,misc=face,anchors=anchors,kind=kind)
roles={
'Hero':role('ffe6b3','111117','101013','121015',130,[15,55,85,95],'zip'),
'BlondeFan':role('f7e4b2','235fc1','e4a6d2','f9dc49',78,[0,15,375,385],'blonde'),
'BrunetteFan':role('efcfa8','d68cb7','2924aa','824e38',59,[0,205,680],'basic'),
'BlueFan':role('fce2ad','c9e3f3','1854a1','392b25',52,[0,225,237,398],'blue'),
'WhiteFan':role('e5d6bd','493047','c3b6d1','e9ecf0',17,[0,250,375,398],'plaid'),
'CapeKid':role('fff0bd','101011','0e0f10','141414',52,[398,415,425,495],'cape'),
'Robber':role('f8d8ad','232128','202025','111015',132,[102,110,183,190],'robber'),
'Police':role('f6d8aa','149cc8','182942','152a55',47,[183,190,205],'police'),
'Driver':role('efd2a1','17406b','172c42','182a4f',47,[666,670],'driver'),
'Girl':role('f8dfc5','94d9ef','a4e1ef','784324',102,[600,607,622,640],'girl'),
'Anchor':role('f9e8d7','233a5b','253a55','82472e',44,[808,817],'anchor'),
'Mom':role('eed9b7','a5c9bc','ddc9a9','f5f0e2',75,[856,870],'mom'),
'General':role('eedcc1','19241c','141b18','253820',92,[967,990],'general'),
'AlienPilot':role('8bf5c8','e3eef5','e4edf6','7ee1aa',5,[1297,1310,1324],'alien'),
'AlienMom':role('9ddc7e','f5e8f3','a4db81','f5d8ed',132,[1336,1350],'alienmom'),
'Statue':role('e2b520','e5b91d','e0b51f','f2c72c',139,[0,29,41],'gold')}
def rgb(h):return tuple(bytes.fromhex(h))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def font(n):
 for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf']:
  if Path(p).exists():return ImageFont.truetype(p,n)
 return ImageFont.load_default()
j=json.load(open(R/'assets/cast/jax/avatar.json'))
source=Image.open(R/'assets/cast/jax/body.png').convert('RGBA')
W,H=source.size; old=np.asarray(source).astype(np.float32)
lum=old[:,:,:3].mean(axis=2)
masks={}
for n,k in j['parts'].items():
 if n=='Head':continue
 m=Image.new('1',(W,H));d=ImageDraw.Draw(m)
 for f in k['faces']:d.polygon([(round(k['uvs'][i][0]*W),round(k['uvs'][i][1]*H)) for i in f],fill=1)
 masks[n]=np.asarray(m)
skinpixels=(old[:,:,0]>160)&(old[:,:,1]>100)&(old[:,:,0]>old[:,:,2]+15)&(old[:,:,0]>old[:,:,1]+8)
boxes={'Torso':(68,132,316,380),'Left Arm':(868,132,1116,252),'Right Arm':(468,388,716,508),'Left Leg':(1668,132,1916,252),'Right Leg':(1268,388,1516,508)}
def mainpatch(n,r):
 w,h=(248,248) if n=='Torso' else (120,248)
 k=r['kind']; skin=rgb(r['skin']); top=rgb(r['top']); bottom=rgb(r['bottom'])
 base=top if 'Leg' not in n else bottom
 im=Image.new('RGB',(w,h),base);d=ImageDraw.Draw(im); side='Arm' in n;leg='Leg' in n
 if side:
  d.rectangle((0,h-10,w,h),fill=skin)
  if k in ('cape','girl'):
   d.rectangle((0,58,w,h),fill=skin if k=='cape' else (245,245,238));d.rectangle((0,h-9,w,h),fill=skin)
  if k=='blonde':d.rectangle((0,h-18,w,h-5),fill=(242,239,222))
  if k=='alien':
   for yy in (38,105,174):d.rectangle((0,yy,w,yy+29),fill=(29,37,56))
  if k=='plaid':
   rr=random.Random(25)
   for z in range(350):
    x=rr.randrange(w);y=rr.randrange(h);s=rr.randint(3,7); d.ellipse((x-s,y-s,x+s,y+s),fill=rr.choice([(171,65,128),(209,115,172),(230,172,209),(115,141,92)]))
  if k=='gold':d.rectangle((0,h-10,w,h),fill=base)
 if leg:
  if k=='plaid':
   for xx in range(0,w,18):d.rectangle((xx,0,xx+6,h),fill=(150,136,160))
   for yy in range(0,h,18):d.rectangle((0,yy,w,yy+6),fill=(175,164,187))
  if k in ('mom','alienmom'):
   d.rectangle((0,0,w,45),fill=(240,239,231));d.rectangle((0,h-30,w,h),fill=(239,235,233))
  if k=='girl':d.rectangle((0,h-17,w,h),fill=(34,91,122))
  if k=='alien':
   d.polygon([(15,0),(93,0),(71,70),(8,111)],fill=(31,57,166));d.polygon([(w-5,115),(w-5,230),(24,207)],fill=(37,61,175))
 if n=='Torso':
  if k=='zip':
   d.rectangle((120,3,127,h-4),fill=(118,119,122));d.line((123,3,123,h-4),fill=(215,213,201),width=2);d.rectangle((119,10,128,28),fill=(178,177,170))
  if k=='blonde':d.rectangle((0,h-18,w,h),fill=(239,234,217))
  if k=='blue':
   d.rectangle((0,h-18,w,h),fill=(84,51,34));d.rectangle((116,h-18,132,h-5),fill=(180,179,158));d.ellipse((175,49,199,73),fill=(37,136,189))
  if k=='plaid':
   for x in range(0,w,14):d.line((x,0,x,h),fill=(165,144,163),width=2)
   for y in range(0,h,14):d.line((0,y,w,y),fill=(165,144,163),width=2)
  if k=='cape':
   d.ellipse((20,12,44,36),fill=(239,204,42));d.ellipse((203,12,227,36),fill=(239,204,42))
   for idx,txt in enumerate(["don't","make","me","mad"]):d.text((124,44+40*idx),txt,anchor='mt',fill=(231,225,202),font=font(31))
   d.ellipse((175,184,200,209),fill=(202,31,38))
  if k=='robber':
   d.rounded_rectangle((48,144,200,217),14,outline=(12,12,17),width=5);d.line((101,12,101,73),fill=(85,84,88),width=3);d.line((145,12,145,73),fill=(85,84,88),width=3)
  if k in ('police','driver'):
   d.polygon([(94,0),(154,0),(124,44)],fill=(32,39,52));d.line((124,44,124,h),fill=(49,66,90),width=2);d.ellipse((175,49,193,67),fill=(232,191,55))
  if k=='girl':
   d.rectangle((22,15,226,240),outline=(77,159,192),width=5);d.arc((90,-5,158,61),0,180,fill=(243,242,235),width=13)
  if k in ('anchor','general'):
   d.polygon([(82,0),(166,0),(124,100)],fill=(238,237,229));d.polygon([(119,19),(129,19),(137,64),(124,89),(112,64)],fill=(34,55,111) if k=='anchor' else (12,12,15))
   if k=='general':
    for yy in (92,128,160,194,223):d.ellipse((117,yy,131,yy+14),fill=(239,195,41))
    for i in range(5):
     for q in range(3):d.rectangle((167+12*i,45+11*q,177+12*i,53+11*q),fill=[(220,35,41),(232,183,45),(53,153,88),(238,235,210),(37,92,157)][(i+q)%5])
    d.ellipse((40,74,62,96),fill=(222,181,50))
  if k in ('mom','alienmom'):
   d.ellipse((74,-19,125,45),fill=(245,244,236));d.ellipse((123,-19,174,45),fill=(245,244,236))
  if k=='alien':
   d.polygon([(27,0),(221,0),(197,50),(149,79),(99,79),(49,50)],fill=(56,71,91));d.polygon([(0,95),(60,121),(71,209),(0,181)],fill=(38,57,177));d.polygon([(248,95),(188,121),(177,209),(248,181)],fill=(38,57,177));d.line((124,81,124,239),fill=(99,111,132),width=3)
 return im.transpose(Image.Transpose.TRANSVERSE)
for role,r in roles.items():
 out=np.zeros_like(old,dtype=np.uint8);out[:,:,:3]=old[:,:,:3];out[:,:,3]=255
 for n,m in masks.items():
  base=np.array(rgb(r['bottom'] if 'Leg' in n else r['top']),dtype=float)
  var=np.clip((lum[m]-np.median(lum[m]))*.095,-10,10)
  out[m,:3]=np.clip(base+var[:,None],0,255).astype(np.uint8)
  if 'Arm' in n and r['kind']!='gold':out[m&skinpixels,:3]=rgb(r['skin'])
 im=Image.fromarray(out)
 for n,box in boxes.items():
  patch=mainpatch(n,r).convert('RGBA').resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.NEAREST)
  im.paste(patch,box[:2])
 outpath=A/(role+'.png');im.save(outpath);r['atlas_sha256']=sha(outpath);r['atlas_path']=str(outpath.relative_to(E))
 r['source_native_geometry']='repo/assets/cast/jax/avatar.json original same six R6 parts/pivots';r['source_original_misc']=r['misc']
(P/'recovery-cast-spec.json').write_text(json.dumps(dict(source_sha256='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133',base_commit='80a4d152e7f34c38513b5b0d8279552b41dc468f',body_source_sha256=sha(R/'assets/cast/jax/avatar.json'),donor_atlas_sha256=sha(R/'assets/cast/jax/body.png'),historical_v8_reference_only=True,roles=roles),indent=2))
print('Atlas and source character spec',len(roles),sha(P/'recovery-cast-spec.json'))
