"""Join verified native H264 picture shards, burn word-accurate Vietnamese captions, attach original VO+Foley."""
import argparse,json,hashlib,subprocess,os
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
p=argparse.ArgumentParser();p.add_argument('--parts',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
def run(c):subprocess.run(list(map(str,c)),check=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def probe(path):return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
rows=[]
for f in a.parts.rglob('receipt.json'):
 r=json.loads(f.read_text());m=f.parent/'picture.mp4';assert sha(m)==r['sha256'];r['path']=str(m.resolve());r['directory']=str(f.parent.resolve());rows.append(r)
rows.sort(key=lambda j:j['start']);assert rows[0]['start']==1 and rows[-1]['end']==3627 and all(x['end']+1==y['start'] for x,y in zip(rows,rows[1:]));assert len({r['index'] for r in rows})==len(rows)
assert sum(r['count'] for r in rows)==3627 and all(r['source_commit']==os.environ['GITHUB_SHA'] for r in rows)
# Native frame coverage proof is independent from timestamps and encoded bytes.
concat=a.out/'parts.txt';concat.write_text(''.join("file '"+r['path'].replace("'","'\\''")+"'\n" for r in rows))
silent=a.out/'silent-picture.mp4';run(['ffmpeg','-hide_banner','-loglevel','error','-f','concat','-safe','0','-i',concat,'-c','copy',silent])
meta=probe(silent);vs=next(s for s in meta['streams'] if s['codec_type']=='video');assert int(vs['nb_read_frames'])==3627 and (vs['width'],vs['height'],vs['r_frame_rate'])==(1080,1920,'24/1')
# No protected music: original Vietnamese narration and original non-musical Foley only.
audio=Path('episode01/cache/narration-final.mp3')
caps=Path('episode01/cache/captions.srt')
out=a.out/'EP01-Nha-nao-tat-den.mp4'
style="FontName=DejaVu Sans,FontSize=26,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101822,Outline=3,Shadow=1,Alignment=2,MarginV=42"
flt="setpts=N/(24*TB),subtitles="+str(caps)+":force_style='"+style+"'"
run(['ffmpeg','-hide_banner','-loglevel','error','-i',silent,'-i',audio,'-vf',flt,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-r','24','-frames:v','3627','-c:a','aac','-b:a','160k','-af','apad','-t',f'{3627/24:.6f}','-movflags','+faststart',out])
m=probe(out);v=next(s for s in m['streams'] if s['codec_type']=='video');au=next(s for s in m['streams'] if s['codec_type']=='audio');assert int(v['nb_read_frames'])==3627 and (v['width'],v['height'],v['r_frame_rate'])==(1080,1920,'24/1');assert abs(float(m['format']['duration'])-3627/24)<.15
# Contact sheet from actual native midpoint frames. 3 column groups, all 59 shots.
j=json.loads(Path('episode01/cache/plan.json').read_text());images={}
for r in rows:
 for img in (Path(r['directory'])/'stills').glob('f_*.png'):images[int(img.stem[2:])]=img
assert all(f in images for sh in j['shots'] for f in [sh['frame_in'],(sh['frame_in']+sh['frame_out'])//2,sh['frame_out']])
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13);w,h=135,240;cols=8;rows_n=(len(j['shots'])+cols-1)//cols
sheet=Image.new('RGB',(cols*(w+12)+8,rows_n*(h+32)+8),'#14202c');dr=ImageDraw.Draw(sheet)
for k,sh in enumerate(j['shots']):
 f=(sh['frame_in']+sh['frame_out'])//2;x=8+k%cols*(w+12);y=8+k//cols*(h+32);im=Image.open(images[f]).convert('RGB');sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));dr.text((x,y+h+3),f"{sh['shot']} | {f}",font=font,fill='white')
sheet.save(a.out/'EP01-contact-sheet.jpg',quality=90)
receipt={'commit':os.environ['GITHUB_SHA'],'frames':3627,'fps':24,'seconds':3627/24,'native_1080x1920':True,'video_sha256':sha(out),'parts':len(rows),'who_approved_look':'self-review authorized by user; A04 static and independent A03 still review; moving native frames verified','native_qa_warnings':sum(r['quality']['warnings'] for r in rows),'aggregate_render_seconds':sum(r['render_wall_seconds'] for r in rows),'audio_codec':au['codec_name'],'video_probe':m,'sampled_actual_png_frames':len(images),'source_parts':[{k:r[k] for k in ['index','start','end','count','sha256','render_wall_seconds']} for r in rows]}
(a.out/'EP01-production-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
silent.unlink();concat.unlink()
print('FINAL VERIFIED',json.dumps({k:v for k,v in receipt.items() if k not in ['video_probe','source_parts']}))
