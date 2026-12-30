"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
from pathlib import Path
import json,hashlib,subprocess,re
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];P=R/'preflight';S=R/'input/SUPERHERO.mp4';assert hashlib.file_digest(S.open('rb'),'sha256').hexdigest()=='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133';D=P/'cast-source-anchors';D.mkdir(exist_ok=True);nums=[0,5,15,29,41,55,85,95,102,110,150,172,183,190,205,225,237,250,267,280,320,375,385,398,415,425,479,495,600,607,622,640,666,670,680,700,730,808,817,856,870,967,990,1297,1310,1324,1336,1350,1395,1450]
expr='+'.join(f'eq(n,{f})' for f in nums);subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-noautorotate','-i',str(S),'-vf',f"select='{expr}'",'-fps_mode','vfr','-an','-pix_fmt','rgb24','-start_number','0',str(D/'frame-%03d.png')],check=True)
rows=[];font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
for i,f in enumerate(nums):
 src=D/f'frame-{i:03d}.png';dest=D/f'f{f:04d}.png';src.rename(dest);rows.append({'ordinal':f,'pts':f*512,'source':{'path':str(dest.relative_to(R)),'sha256':hashlib.file_digest(dest.open('rb'),'sha256').hexdigest()}})
for k in range(0,len(nums),16):
 board=Image.new('RGB',(8*180,2*344),(25,27,32));d=ImageDraw.Draw(board)
 for j,f in enumerate(nums[k:k+16]):
  x=j%8*180;y=j//8*344;board.paste(Image.open(D/f'f{f:04d}.png').convert('RGB').resize((180,320)),(x,y+24));d.text((x+4,y+3),f'Original f{f}',font=font,fill='white')
 board.save(D/f'original-cast-source-anchors-{k//16+1:02}.jpg',quality=94)
files=[]
for p in (P/'face-input').rglob('texture.*.png'):
 if p.parent.name!='Misc':continue
 q=re.fullmatch(r'texture\.(\d{4})\.png',p.name)
 if q:files.append((int(q.group(1)),p))
files.sort();assert len(files)==140,(len(files),files[:4]);
for k in range(0,140,70):
 board=Image.new('RGB',(10*120,7*142),(31,32,38));d=ImageDraw.Draw(board)
 for j,(n,p) in enumerate(files[k:k+70]):
  x=j%10*120;y=j//10*142;im=Image.open(p).convert('RGBA').resize((112,112));back=Image.new('RGBA',(112,112),(227,201,163,255));back.alpha_composite(im);board.paste(back.convert('RGB'),(x+4,y+3));d.text((x+10,y+118),f'Misc {n:03}',font=font,fill='white')
 board.save(P/f'native-Misc-catalog-recovered-{k//70+1}.jpg',quality=92)
(P/'cast-source-original-anchor-manifest.json').write_text(json.dumps({'episode':'SUPERHERO','source_sha256':'1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133','actual_native_source_frame_anchors':rows,'canonical_Misc_file_count':len(files),'canonical_texture_files':[{'id':n,'path':str(p.relative_to(R)),'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()}for n,p in files],'status':'SOURCE AND EXACT NATIVE TEXTURE INPUTS ONLY, NO CAST BUILT'},indent=2)+'\n');print('actual source role anchors',len(rows),'original Misc files',len(files),flush=True)
