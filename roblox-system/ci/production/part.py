"""Native render and encode one frame span. Validate actual Blender PNGs, no interpolation/loop."""
import argparse,hashlib,json,os,shutil,subprocess,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--blender',required=True);p.add_argument('--index',type=int,required=True);p.add_argument('--start',type=int,required=True);p.add_argument('--end',type=int,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
def run(c):subprocess.run(list(map(str,c)),check=True)
def probe(path):return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_read_frames','-of','json',str(path)]))['streams'][0]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
a.out.mkdir(parents=True,exist_ok=False);raw=a.out/'frames';plan=Path('episode01/cache/plan.json');j=json.loads(plan.read_text())
t=time.monotonic()
run([a.blender,'-b','--factory-startup','--disable-autoexec','--python-exit-code','2','-t','4','-P','04_blender/scripts/ep01_render.py','--','--plan',plan,'--out',raw,'--mode','shard','--quality','production','--batch','--start',a.start,'--end',a.end])
elapsed=time.monotonic()-t
q=json.loads((raw/'qa.json').read_text());assert q['engine']=='BLENDER_EEVEE_NEXT' and q['fps']==24 and q['resolution']==[1080,1920,100] and q['samples']==8
files=[raw/('f_%06d.png'%f) for f in range(a.start,a.end+1)]
assert all(x.stat().st_size>1024 for x in files)
from PIL import Image
for x in files:
 with Image.open(x) as im:assert im.size==(1080,1920)
samples=a.out/'stills';samples.mkdir()
# Three actual native frames per story shot, not extra render. A part may contain no requested samples.
frames={f for sh in j['shots'] for f in [sh['frame_in'],(sh['frame_in']+sh['frame_out'])//2,sh['frame_out']]}
for f in sorted(frames.intersection(range(a.start,a.end+1))):shutil.copy2(raw/('f_%06d.png'%f),samples/('f_%06d.png'%f))
mp=a.out/'picture.mp4';n=a.end-a.start+1
run(['ffmpeg','-hide_banner','-loglevel','error','-framerate','24','-start_number',a.start,'-i',raw/'f_%06d.png','-frames:v',n,'-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-r','24','-threads','4','-an','-movflags','+faststart',mp])
info=probe(mp);assert (info['width'],info['height'],info['r_frame_rate'],int(info['nb_read_frames']))==(1080,1920,'24/1',n)
receipt={'index':a.index,'start':a.start,'end':a.end,'count':n,'sha256':sha(mp),'render_wall_seconds':elapsed,'effective_seconds_per_frame':elapsed/n,'quality':q,'source_commit':os.environ.get('GITHUB_SHA','local'),'probe':info,'frame_hashes':{p.name:sha(p) for p in files if int(p.stem[2:]) in frames},'approval':'self-approval of look per user authorization; final output checks separate'}
(a.out/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2));print('NATIVE_PART_VERIFIED',json.dumps({k:v for k,v in receipt.items() if k not in ['quality','frame_hashes']}),flush=True)
# Native primary frames are reproducible, actual MP4 and selected proof frames retained.
shutil.rmtree(raw)
