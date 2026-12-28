"""Visual evidence from actual native motion, not a second render job. Three slots per story shot."""
import json,sys
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True);E=Path(__file__).resolve().parent;rows=json.loads((E/'cue/plan.json').read_text())['shots'];parts=[json.loads(f.read_text()) for f in root.rglob('EP2_S*-*.json')];summary=[]
for page in range(0,59,8):
 w,h=125,222;sheet=Image.new('RGB',(4*3*w,2*(h+42)),(21,34,38));dr=ImageDraw.Draw(sheet)
 for idx in range(page,min(59,page+8)):
  tag=f'EP2_S{idx+1:02}';shot=rows[idx];n=shot['frame_out']-shot['frame_in']+1;group=[r for r in parts if r['tag']==tag];evid=[sample for q in group for sample in q['samples']];assert sorted(it['frame'] for it in evid)==sorted({1,(n+1)//2,n}),tag
  al=sorted(evid,key=lambda it:it['frame']);x=((idx-page)%4)*3*w;y=((idx-page)//4)*(h+42)
  for j,r in enumerate(al):
   candidates=list(root.rglob(r['inspection_jpg']));assert len(candidates)==1;im=Image.open(candidates[0]).convert('RGB');sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x+j*w,y))
  dr.text((x+3,y+h+4),f'{tag} | {group[0]["stage"]} / {group[0]["setup"]}',fill='#f0e1c0');dr.text((x+3,y+h+20),'native frames: '+', '.join(str(v['frame']) for v in al),fill='#a5c7bd');summary.append({'shot':tag,'stage':group[0]['stage'],'setup':group[0]['setup'],'samples':al})
 sheet.save(out/f'EP02-quality-{page+1:02}.jpg',quality=92)
assert len(summary)==59;assert sum(len(x['samples']) for x in summary)==177;(out/'native-extracted-177.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
