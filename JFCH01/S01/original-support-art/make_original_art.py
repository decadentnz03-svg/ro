"""Original flat vector-like Roblox character art, no source pixels or downloaded face pack."""
from PIL import Image,ImageDraw
from pathlib import Path
import random,math,json,hashlib
p=Path(__file__).resolve().parent
S=512
skins={'Grandma':(244,215,180),'Uncle':(242,204,160),'Neighbor':(226,189,143)}
ink=(24,18,15)
def face(name):
 im=Image.new('RGB',(S,S),skins[name]);d=ImageDraw.Draw(im)
 if name=='Grandma':
  # distinct original warm elder dot eyes and a small cheerful curved smile
  for x in (207,305):d.ellipse((x-9,217-13,x+9,217+13),fill=ink)
  d.arc((202,227,310,338),15,165,fill=ink,width=8)
  d.ellipse((205,287,213,295),fill=ink);d.ellipse((299,287,307,295),fill=ink)
 elif name=='Uncle':
  # original worried graphic face, not a copied Misc atlas; tight white eyes, creased brows
  for x in (203,308):
   d.ellipse((x-32,180,x+32,252),fill=(255,251,243),outline=ink,width=7)
   d.ellipse((x-6,210,x+6,224),fill=ink)
  d.line([(173,165),(200,151),(230,164)],fill=ink,width=8,joint='curve')
  d.line([(279,160),(309,148),(336,169)],fill=ink,width=8,joint='curve')
  d.line([(219,306),(236,286),(253,286),(275,301),(298,296)],fill=ink,width=8,joint='curve')
 else:
  # original stern bald neighbor with restrained square spectacles and a small irritated mouth
  for x in (207,305):
   d.rounded_rectangle((x-43,185,x+43,235),radius=10,fill=(255,249,234),outline=ink,width=7)
   d.ellipse((x-6,204,x+6,218),fill=ink)
  d.line([(250,204),(262,204)],fill=ink,width=6)
  d.line([(166,179),(234,188)],fill=ink,width=8);d.line([(280,188),(346,179)],fill=ink,width=8)
  d.line([(220,302),(251,294),(284,302)],fill=ink,width=8,joint='curve')
 im.save(p/(name+'_face_original.png'))
for n in skins:face(n)
S=1024
def floral():
 rng=random.Random(32754);im=Image.new('RGB',(S,S),(235,218,192));d=ImageDraw.Draw(im)
 # original hand-authored stylized rose/leaf motifs; sparse dark sage foliage, soft rose colors
 for iy,y in enumerate(range(-12,S+35,39)):
  for ix,x in enumerate(range(-10,S+35,38)):
   x+=rng.randint(-7,7)+(iy%2)*7;y0=y+rng.randint(-8,8);r=rng.randint(8,13)
   theta=rng.uniform(0,math.tau)
   for j in range(2):
    a=theta+j*2.1;l=r+6
    xx=x+int(math.cos(a)*l);yy=y0+int(math.sin(a)*l)
    d.polygon([(x,y0),(xx,yy),(xx-5,yy+6),(x-4,y0+4)],fill=(64,111,67) if j==0 else (95,132,79))
   petals=[(184,66,74),(210,104,109),(226,140,135),(156,55,68)]
   for j in range(5):
    a=theta+math.tau*j/5;xx=x+math.cos(a)*r*.55;yy=y0+math.sin(a)*r*.55
    d.ellipse((xx-r*.62,yy-r*.62,xx+r*.62,yy+r*.62),fill=petals[(j+ix)%len(petals)])
   d.ellipse((x-3,y0-3,x+3,y0+3),fill=(239,185,151))
 im.save(p/'Grandma_original_floral.png')
floral()
def plaid(name,base,primary,secondary,period,pin):
 im=Image.new('RGB',(S,S),base);d=ImageDraw.Draw(im)
 for x in range(0,S,period):
  d.rectangle((x,0,x+period//3,S),fill=primary);d.rectangle((x+period//2,0,x+period//2+pin,S),fill=secondary)
 for y in range(0,S,period):
  d.rectangle((0,y,S,y+period//3),fill=primary);d.rectangle((0,y+period//2,S,y+period//2+pin),fill=secondary)
 for x in range(0,S,period):
  for y in range(0,S,period):d.rectangle((x,y,x+period//3,y+period//3),fill=tuple(int(c*.7) for c in primary))
 im.save(p/name)
plaid('Neighbor_original_jacket_plaid.png',(39,26,21),(80,51,33),(139,92,59),30,2)
plaid('Neighbor_original_trouser_check.png',(57,45,31),(93,71,45),(155,130,85),17,1)
for name,base,detail in [('Grandma_original_cream.png',(236,222,202),(248,242,228)),('Uncle_original_black.png',(20,22,28),(34,36,42))]:
 im=Image.new('RGB',(S,S),base);d=ImageDraw.Draw(im)
 # clean authored simple graphic garment seam; no weave/photoreal texture
 for y in range(0,S,82):d.line((0,y,S,y),fill=detail,width=2)
 im.save(p/name)
data={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(p.glob('*.png'))}
(p/'original-art-manifest.json').write_text(json.dumps({'method':'Original programmatically drawn graphic face/wardrobe PNGs. No source pixels, source atlases, photoreal textures or reconstruction of prior face-pack art. Source role motifs only: smiling floral Grandma; black/white-haired worried Uncle; bald stern bespectacled brown plaid Neighbor. Original native R6 meshes/UV/joints/hair silhouettes preserved.','images':data,'skin_colors_srgb':skins},indent=2)+'\n')
print(data)
