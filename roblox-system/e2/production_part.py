"""Preserve real native start/mid/end frames, not re-rendered lookalikes; efficient single pass per native frame."""
import hashlib,json,sys,subprocess
from pathlib import Path
from PIL import Image,ImageStat
root,out=map(Path,sys.argv[1:3]);i,lo,hi,n=map(int,sys.argv[3:]);tag=f'EP2_S{i:02}';duration=hi-lo+1;files=[root/(tag+f'-f_{f:04}.png') for f in range(lo,hi+1)];assert all(f.is_file() for f in files),(tag,lo,hi);qa=out/'quality';qa.mkdir(parents=True,exist_ok=True)
frames=[]
for f in sorted({1,(n+1)//2,n}):
 if not lo<=f<=hi:continue
 src=root/(tag+f'-f_{f:04}.png');im=Image.open(src).convert('RGB');assert im.size==(1080,1920);im.thumbnail((360,640),Image.Resampling.LANCZOS);stat=ImageStat.Stat(im.convert('L'));assert stat.stddev[0]>2.3,(tag,f,'visually blank')
 name=tag+f'-native-{f:04}';im.save(qa/(name+'.jpg'),quality=93,subsampling=0);frames.append({'frame':f,'native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'inspection_jpg':name+'.jpg','preview_from_native_pixels':True,'display_luma_stddev':round(stat.stddev[0],2)})
 # Retain the actual native PNG per sample in this shard, not fabricated/upscaled.
 (qa/(name+'.png')).write_bytes(src.read_bytes())
clip=out/(tag+f'-{lo:04}.mp4');subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number',str(lo),'-i',str(root/(tag+'-f_%04d.png')),'-frames:v',str(duration),'-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(clip)],check=True)
d=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(clip)]))['streams'][0];assert (d['width'],d['height'],int(d['nb_frames']),d['r_frame_rate'])==(1080,1920,duration,'24/1')
direc=json.loads((root/(tag+'.json')).read_text());(qa/(tag+f'-{lo:04}.json')).write_text(json.dumps({'tag':tag,'first':lo,'last':hi,'samples':frames,'rendered':d,'geometry':direc['samples'],'setup':direc['shot']['setup'],'stage':direc['shot']['stage']},ensure_ascii=False,indent=2))
