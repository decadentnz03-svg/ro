"""Validate every expected chunk's identity, frame count, dimensions and fps before concatenation."""
import json,subprocess,sys
from pathlib import Path
p,out=map(Path,sys.argv[1:]);root=Path(__file__).parent;plan=json.loads((root/'cue/plan.json').read_text());parts=[];length=0
for i,shot in enumerate(plan['shots'],1):
 n=shot['frame_out']-shot['frame_in']+1
 for f in range(1,n+1,36):
  clip=p/f'EP2_S{i:02}-{f:04}.mp4';assert clip.is_file(),clip
  d=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,r_frame_rate','-of','json',str(clip)]))['streams'][0]
  assert (d['width'],d['height'],d['r_frame_rate'],int(d['nb_frames']))==(1080,1920,'24/1',min(36,n-f+1)),(clip,d)
  parts.append(f"file '{clip}'");length+=int(d['nb_frames'])
assert length==plan['frames'];out.write_text('\n'.join(parts)+'\n')
