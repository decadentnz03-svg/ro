"""Official public thumbnails, not a downloaded asset pack. Private choice sheet."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import urllib.request,urllib.parse,json,io,sys
from fetch_roblox import ITEMS,AS
from fetch_hair import HAIR
ids={**{k:v[0] for k,v in ITEMS.items()},**HAIR}
u='https://thumbnails.roblox.com/v1/assets?'+urllib.parse.urlencode({'assetIds':','.join(str(x) for x in ids),'size':'420x420','format':'Png','isCircular':'false'})
with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'InThisTownStudio/1.0'}),timeout=40) as r:data=json.load(r)
by={int(x['targetId']):x for x in data['data']}
out=Path('06_qa/generated');out.mkdir(parents=True,exist_ok=True)
W=330;H=342;canvas=Image.new('RGB',(3*W,3*H+58),'#e4e7e9');d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24);d.text((20,14),'ROBLOX / TRANG PHỤC & TÓC MIỄN PHÍ',font=title,fill='#152136')
for i,(k,n) in enumerate(ids.items()):
 a=by[k]
 if a['state']!='Completed' or not a.get('imageUrl'):raise RuntimeError(f'Ảnh catalog {k} chưa có; không thay ảnh giả.')
 with urllib.request.urlopen(a['imageUrl'],timeout=30) as r:im=Image.open(io.BytesIO(r.read(4_000_000))).convert('RGBA')
 im.thumbnail((280,280));x=(i%3)*W;y=58+(i//3)*H;bg=Image.new('RGBA',(W-14,280),'white');bg.alpha_composite(im,((bg.width-im.width)//2,0));canvas.paste(bg.convert('RGB'),(x+7,y))
 d.text((x+14,y+285),n,font=font,fill='#152136');d.text((x+14,y+307),f'Roblox · ID {k} · miễn phí lúc kiểm',font=font,fill='#45546b')
canvas.save(out/'catalog-09-item.png')
