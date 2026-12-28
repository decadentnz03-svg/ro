"""Đóng đoạn thật H264 24fps; 3 still chọn từ chính frame native. Không nội suy/nhân đôi, không upscale."""
import os,sys,json,hashlib,shutil,subprocess
from pathlib import Path
from PIL import Image
E=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(E));from media import P,subtitles
def run(*args):subprocess.run(list(map(str,args)),check=True)
def probe(file):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(file)]))
def verify(file,n):
 s=probe(file)['streams'][0];assert s['codec_name']=='h264' and (s['width'],s['height'],s['r_frame_rate'],int(s['nb_frames']))==(1080,1920,'24/1',n);return s
def getsha(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def seg(d,i,lo,hi,out):
 out.mkdir(parents=True,exist_ok=True);row=P['shots'][i-1];shot=row['shot'];q=json.loads((d/f'{shot}-{lo:05}-qa.json').read_text());frames=range(lo,hi+1);files=list(sorted((d/shot).glob('p_*.png')));assert [int(x.stem[2:]) for x in files]==list(frames)
 assert all(q['hashes'][str(f)]==getsha(p) for f,p in zip(frames,files));name=out/f'{shot}-{lo:05}.mp4'
 with Image.open(files[0]) as im:assert im.size==(1080,1920)
 run('ffmpeg','-y','-nostdin','-loglevel','error','-framerate','24','-start_number',lo,'-i',d/shot/'p_%04d.png','-frames:v',len(files),'-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','veryfast','-movflags','+faststart',name);verify(name,len(files))
 q['encoded_sha256']=getsha(name);(out/(name.stem+'.json')).write_text(json.dumps(q,ensure_ascii=False))
 a,b=row['frame_in'],row['frame_out']
 for f in {a,(a+b)//2,b}:
  if f not in frames:continue
  with Image.open(files[f-lo]) as im:im.convert('RGB').resize((270,480),Image.Resampling.LANCZOS).save(out/f'{shot}-{f:05}.jpg',quality=91)
def finish(d,out,limit=None):
 # When the parent run assembles, use ONLY the exact scheduled replacement pieces for 4 defective hand shots.
 # Workflows checkout the latest branch at delivery; do not publish known broken older hands if the marker is missing.
 inputs={p.name:p for p in d.glob('S*.mp4')};patch_receipt=None
 if not limit and os.getenv('GITHUB_RUN_ID')=='52374681800' and (E/'handfix/request.json').is_file():
  rdir=E/'preview/production/52374681800/handfix';patch_receipt=json.loads((rdir/'corrected.json').read_text())
  if (E/'bodylink/request.json').is_file():assert patch_receipt.get('version')==2,'missing final verified first-frame contact replacements'
  assert patch_receipt['base_run']==52374681800 and sorted(patch_receipt['shots'])==[1,11,14,32]
  for entry in patch_receipt['segments']:
   filename=entry['name'];f=rdir/'parts'/filename
   assert filename in inputs and getsha(f)==entry['sha256']
   src=json.loads(f.with_suffix('.json').read_text());assert src.get('handfix') and int(src['shot'][1:]) in [1,11,14,32] and src['source']==entry.get('source',patch_receipt['source'])
   inputs[filename]=f
  for i in [1,11,14,32]:
   for f in (rdir/'parts').glob(f'S{i:02}-*.jpg'):shutil.copyfile(f,d/f.name)
 out.mkdir(parents=True,exist_ok=True);n=0;segments=[];hashes=[];shots=set();stills=list(d.glob('S*.jpg'));seen=set()
 for file in [inputs[k] for k in sorted(inputs)]:
  meta=json.loads(file.with_suffix('.json').read_text());fs=meta['rendered']
  if limit and fs[0]>limit:continue
  assert fs==list(range(n+1,n+len(fs)+1)),('frame gap',n,fs[:2],file);assert getsha(file)==meta['encoded_sha256'];verify(file,len(fs));n+=len(fs);segments.append(file.resolve());shots.add(meta['shot']);seen.add(meta['source']);hashes.append(dict(part=file.name,sha256=meta['encoded_sha256'],frame_in=fs[0],frame_out=fs[-1]))
 assert n==(limit or P['frames']),(n,len(segments))
 if patch_receipt:
  assert seen==({'b85dc3204a1fef6eef642a94a12cb4ff36b2c60f'}|{x.get('source',patch_receipt['source']) for x in patch_receipt['segments']})
  for f in inputs.values():
   meta=json.loads(f.with_suffix('.json').read_text());isfix=int(meta['shot'][1:]) in [1,11,14,32]
   assert bool(meta.get('handfix'))==isfix
 elif limit and len(seen)>1:
  assert seen=={'dd4a063873897bf411f9e3e75549acb4eb189e40',os.environ['GITHUB_SHA']} and limit==71
  for f in inputs.values():
   m=json.loads(f.with_suffix('.json').read_text());assert bool(m.get('bodylink_verified'))==(m['rendered'][0]==1) and bool(m.get('handfix')) and m['shot']=='S01'
 else:assert len(seen)==1
 assert limit or (len(shots)==46 and len(stills)==138),(len(shots),len(stills))
 file=out/('tap-03-cay-phan-ve-loi-thoat.mp4' if not limit else 'tap-03-mo-canh-1080.mp4');ls=out/'concat.txt';ls.write_text(''.join("file '"+str(f)+"'\n" for f in segments));ass=out/'phu-de.ass';subtitles(ass)
 run('ffmpeg','-y','-nostdin','-loglevel','error','-f','concat','-safe','0','-i',ls,'-i',E/'data/voice.ogg','-filter:v','setpts=N/(24*TB),ass='+str(ass),'-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','128k','-af','apad','-t',str(n/24),'-movflags','+faststart',file)
 verify(file,n);v=probe(file);assert any(s['codec_type']=='audio' and int(s['channels'])>=1 for s in v['streams']);ls.unlink()
 (out/'kiem-tra.json').write_text(json.dumps(dict(sha256=getsha(file),source_commit=(next(iter(seen)) if len(seen)==1 else os.getenv('GITHUB_SHA') if limit else 'b85dc3204a1fef6eef642a94a12cb4ff36b2c60f'),source_commits=sorted(seen),hand_fix=patch_receipt,run=os.getenv('GITHUB_RUN_ID'),native_resolution=[1080,1920],fps=24,frame_count=n,shots=len(shots),voice_clock_words=len(P['captions']),music=False,preview=bool(limit),stills=len(stills),segments=hashes),ensure_ascii=False,indent=2))
 if not limit:
  from PIL import ImageDraw
  tiled=Image.new('RGB',(3*135*3,16*(240+20)),(35,43,45));pen=ImageDraw.Draw(tiled)
  for j,row in enumerate(P['shots']):
   files=sorted(d.glob(row['shot']+'-*.jpg'));assert len(files)==3
   for k,f in enumerate(files):
    tiled.paste(Image.open(f).resize((135,240),Image.Resampling.LANCZOS),((j%3)*405+k*135,(j//3)*260))
   pen.text(((j%3)*405+2,(j//3)*260+242),row['shot']+' | start / mid / end',fill='white')
  tiled.save(out/'138-khung-tren-phim.jpg',quality=88)
if __name__=='__main__':
 if sys.argv[1]=='seg':seg(Path(sys.argv[2]),*map(int,sys.argv[3:6]),Path(sys.argv[6]))
 else:finish(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else None)
