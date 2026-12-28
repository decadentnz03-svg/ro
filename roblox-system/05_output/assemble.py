"""Ghép video PNG sequence + narration, optional SRT; không lấy nhạc ngoài."""
import argparse,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--frames',default='05_output/final_frames/f_%04d.png');p.add_argument('--voice',type=Path,required=True);p.add_argument('--out',default='05_output/short.mp4');p.add_argument('--fps',type=int,default=24);a=p.parse_args()
if not a.voice.is_file():p.error('Thiếu narration đã được duyệt.')
subprocess.run(['ffmpeg','-nostdin','-n','-framerate',str(a.fps),'-i',a.frames,'-i',str(a.voice),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-shortest',a.out],check=True)
