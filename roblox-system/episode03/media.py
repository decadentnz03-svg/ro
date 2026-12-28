"""Mã hóa/mix caption từng từ; ảnh trong video luôn là frame Blender thực."""
from pathlib import Path
import subprocess,sys,json,hashlib,os
from PIL import Image,ImageDraw,ImageFont
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;P=json.loads((HERE/'data/plan.json').read_text())
def ass_time(t):
 d=round(t*100);h,d=divmod(d,360000);m,d=divmod(d,6000);s,d=divmod(d,100);return f'{h}:{m:02}:{s:02}.{d:02}'
def subtitles(path):
 out=['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 2','ScaledBorderAndShadow: yes','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: VI,DejaVu Sans,66,&H00FFFFFF,&H004BEFFF,&H00422E21,&H88291D19,-1,0,0,0,100,100,0,0,1,5,2,2,66,66,262,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 words=P['captions'];cuts={s['word_index'] for s in P['shots']}
 for i in range(len(words)):
  j=i
  while j>0 and j not in cuts and j%4!=0:j-=1
  end=i+1
  while end<len(words) and end not in cuts and end%4!=0:end+=1
  t=' '.join(('{\\c&H68E9FF&}'+words[k]['word']+'{\\c&HFFFFFF&}') if i==k else words[k]['word'] for k in range(j,end))
  last=words[i+1]['start_s'] if i+1<len(words) else words[i]['end_s']
  out.append('Dialogue: 0,'+ass_time(words[i]['start_s'])+','+ass_time(last)+',VI,,0,0,0,,'+t)
 path.write_text('\n'.join(out)+'\n')
def video(src,out,total):
 v=src/'frames';fs=list(sorted(v.glob('*.png')));assert len(fs)==total and int(fs[0].stem)==1 and int(fs[-1].stem)==total
 assert all(int(p.stem)==i+1 for i,p in enumerate(fs))
 ass=out.with_suffix('.ass');subtitles(ass);audio=HERE/'data/voice.ogg'
 subprocess.run(['ffmpeg','-y','-nostdin','-loglevel','error','-framerate','24','-start_number','1','-i',str(v/'%06d.png'),'-i',str(audio),'-vf',f'ass={ass}','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-preset','veryfast','-c:a','aac','-b:a','128k','-t',str(total/24),'-movflags','+faststart',str(out)],check=True)
 summary=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));vid=next(x for x in summary['streams'] if x['codec_type']=='video');assert int(vid['nb_frames'])==total and vid['r_frame_rate']=='24/1';assert any(s['codec_type']=='audio' for s in summary['streams'])
 (out.with_suffix('.json')).write_text(json.dumps({'video':vid,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'source_commit':os.getenv('GITHUB_SHA'),'run':os.getenv('GITHUB_RUN_ID'),'frames_real_blender':total,'seconds':total/24,'not_final':total!=P['frames']},indent=2))
def sheet(src,out):
 files=sorted(src.glob('S*/*.png'));assert files
 first_by_act={}
 for f in files:first_by_act.setdefault(f.parent.name,[]).append(f)
 samples=[ls[len(ls)//2] for ls in first_by_act.values()];w=216 if len(samples)<=6 else 150;h=round(w*16/9);cols=min(4,len(samples));rows=(len(samples)+cols-1)//cols
 sheet=Image.new('RGB',(cols*w,rows*(h+36)),(28,38,44));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
 for i,f in enumerate(samples):
  x=i%cols*w;y=i//cols*(h+36);im=Image.open(f).convert('RGB').resize((w,h),Image.Resampling.LANCZOS);sheet.paste(im,(x,y));d.text((x+7,y+h+6),f.parent.name+'  ·  F'+str(int(f.stem)),font=font,fill='white')
 sheet.save(out,quality=92)
if __name__=='__main__':
 if sys.argv[1]=='sheet':sheet(Path(sys.argv[2]),Path(sys.argv[3]))
 else:video(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]))
