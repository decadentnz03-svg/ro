"""Compose actual source/native frames only, never fabricate absent native frame."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys,json,hashlib
P=Path(__file__).resolve().parents[1]
tag=sys.argv[1];D=P/'production/SCENE01'/tag
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=sorted(D.glob('f*.png'))
assert files,'No actual native render'
fs=[int(p.stem[1:]) for p in files]
if len(sys.argv)>2:
 selected=[int(x) for x in sys.argv[2].split(',')];assert set(selected)<=set(fs);fs=selected
C=2;w,h=270,480;rows=(len(fs)+C-1)//C
out=Image.new('RGB',(C*w*2,rows*(h+35)),(25,26,31));d=ImageDraw.Draw(out)
manifest=[]
for i,f in enumerate(fs):
 sp=P/f'source/context174/f{f:04d}.png';rp=D/f'f{f:04d}.png'
 a=Image.open(sp).convert('RGB').resize((w,h),Image.Resampling.LANCZOS);r=Image.open(rp).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
 x=i%C*w*2;y=i//C*(h+35)
 out.paste(a,(x,y+35));out.paste(r,(x+w,y+35));d.text((x+5,y+8),f'F{f:03d} SOURCE',fill='white');d.text((x+w+5,y+8),'NATIVE CANDIDATE '+tag,fill='white')
 manifest.append({'ordinal':f,'source_pts':f*256,'source_sha256':sha(sp),'actual_native_sha256':sha(rp)})
p=P/'production/SCENE01'/f'Agent1-PRINCIPAL-SCENE01-{tag}-actual-source-native-board.jpg'
out.save(p,quality=92);p.with_suffix('.json').write_text(json.dumps({'candidate':tag,'actual_pairs':manifest,'not_formal_approval':True},indent=2))
print(p.name,sha(p))
