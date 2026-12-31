"""Actual native output comparison only; no generated substitutes. Boards private. Exact source images remain private."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageDraw,ImageFont
O=Path(__file__).parent;R=O.parents[1];tag=sys.argv[1] if len(sys.argv)>1 else 'C';render=O/'render'/tag;anchors=[0,20,46,65,90,144,166,205,253,310,350,368];S=R/'source/context-native-1080';D=R/'handoff/historical-render-before/decoded-render-frames';out=O/'evidence';h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
for n in anchors:assert (render/f'f{n:04d}.png').exists(),n
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
labels=['Moving','Moving','Dad source lifted shoe','Landing','Mom love','Brace','Physical lift','Carry','Still inside','Cooking','Highway','Scene1 payoff']
# 3 pairs per row, each phone image clearly labeled, source and actual native rendered same n/time.
W=180;H=320;board=Image.new('RGB',(3*(W*2+6),4*(H+36)),(23,29,36));d=ImageDraw.Draw(board);refs=[]
for j,n in enumerate(anchors):
 x=j%3*(W*2+6);y=j//3*(H+36);sr=S/f'f{n:04d}.png';rr=render/f'f{n:04d}.png';su=Image.open(sr).convert('RGB').resize((W,H),Image.Resampling.LANCZOS);rv=Image.open(rr).convert('RGB').resize((W,H),Image.Resampling.LANCZOS);d.text((x+3,y+2),f'f{n:04d} {n/60:.3f}s | {labels[j]}',font=font,fill=(250,250,250));d.text((x+3,y+18),'SOURCE',font=font,fill=(240,240,240));d.text((x+W+3,y+18),f'ACTUAL NATIVE {tag}',font=font,fill=(240,240,240));board.paste(su,(x,y+35));board.paste(rv,(x+W,y+35));refs.append({'ordinal':n,'source_pts':n*256,'source_sha256':h(sr),'actual_render_sha256':h(rr)})
path=out/f'Agent4-WHOLEHOUSE-SCENE01-{tag}-actual-12-anchor-source-native.jpg';board.save(path,quality=92)
# Owner old sent clip exact recovered decoding vs new actual rendered source, labeled historical only. User's prior color/hover/body slide context.
W=240;H=427;board=Image.new('RGB',(W*3,(H+28)*4),(24,30,35));d=ImageDraw.Draw(board)
for j,n in enumerate([0,20,46,65]):
 y=j*(H+28);d.text((3,y+5),f'f{n:04d} original source',font=font,fill=(240,240,240));d.text((W+3,y+5),'OLD R4G owner preview',font=font,fill=(240,240,240));d.text((2*W+3,y+5),f'NEW ACTUAL NATIVE {tag}',font=font,fill=(240,240,240));
 for v,p in enumerate([S/f'f{n:04d}.png',D/f'f{n:04d}.png',render/f'f{n:04d}.png']):board.paste(Image.open(p).convert('RGB').resize((W,H),Image.Resampling.LANCZOS),(v*W,y+27))
path2=out/f'Agent4-WHOLEHOUSE-SCENE01-{tag}-actual-owner-motion-before-after.jpg';board.save(path2,quality=92)
(out/f'{tag}-actual-anchor-visual-checkpoint.json').write_text(json.dumps({'source_and_actual_native_same_ordinal':refs,'actual_anchor_board_sha256':h(path),'actual_historical_before_only_board_sha256':h(path2),'status':'Actual source/native scene representative anchor preview, not full scene pass; actual historical owner-preview decoded before only.'},indent=2));print(path,h(path));print(path2,h(path2))
