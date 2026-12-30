"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,hashlib
E=Path(__file__).resolve().parents[1];P=E/'preflight';D=P/'recovered-cast-witnesses'
roles=json.loads((P/'recovery-native-build-proof.json').read_text())['role_order'];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for j in range(4):
 for v in ('front','side','back'):
  img=Image.open(D/f'group{j+1}-{v}.png').convert('RGB')
  for k,r in enumerate(roles[j*4:j*4+4]):
   # Orthographic x centers from known 22.1 scene width, 5.3 native spacing; evidence is pixel crop only.
   x=img.width/2+(k-1.5)*5.3*img.width/22.1
   crop=img.crop((round(x-180),0,round(x+180),img.height));crop.save(D/f'{r}-{v}.png')
for j in range(4):
 board=Image.new('RGB',(4*280,3*400+68),(31,34,42));d=ImageDraw.Draw(board)
 d.text((16,9),'Agent 2 SUPERHERO — native recovery cast preflight (not film)',font=font,fill=(240,243,249))
 for k,r in enumerate(roles[j*4:j*4+4]):
  d.text((k*280+12,37),r,font=font,fill=(250,250,250))
  for i,v in enumerate(('front','side','back')):
   im=Image.open(D/f'{r}-{v}.png');im.thumbnail((270,366));x=k*280+(280-im.width)//2;y=66+i*400
   board.paste(im,(x,y));d.text((k*280+12,y+368),v,font=small,fill='white')
 board.save(D/f'cast-recovery-group{j+1}.jpg',quality=91)
print('actual 16x3 native crop witnesses',len(list(D.glob('*-front.png'))),flush=True)
