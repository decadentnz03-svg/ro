"""Measure actual encoded preview; no reference footage/audio used or distributed.
Same 64×112 RGB upper-73% native-frame detector used in EP2 audit. Thresholds are
project tripwires, not an assertion that camera movement equals pixel difference.
"""
import json,math,statistics,subprocess,re,pathlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from gate import *
def ffprobe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(path)]))
def rate(s):
 a,b=s.split('/');return float(a)/float(b)
def decode(path,w,h,select=None):
 vf=f'scale={w}:{h}:flags=area'
 if select is not None:
  vf="select="+("+".join(f"eq(n\\,{f-1})" for f in select))+','+vf
 data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-an','-vf',vf,'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
 x=np.frombuffer(data,np.uint8)
 if x.size%(w*h*3):raise RuntimeError('Malformed decode data')
 return x.reshape((-1,h,w,3))
def cut_peaks(d,threshold=CUT_MAD):
 peaks=[]
 for i in range(len(d)):
  if d[i]>=threshold and d[i]>=max(d[max(0,i-4):min(len(d),i+5)]):
   k=i+2 # first frame after transition, one-based
   if peaks and k-peaks[-1]<=4:
    if d[i]>d[peaks[-1]-2]:peaks[-1]=k
   else:peaks.append(k)
 return peaks
def loudness(path):
 p=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-vn','-af','loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 parts=re.findall(r'\{[^{}]*"input_i"[^{}]*\}',p.stderr,re.S)
 if not parts:raise RuntimeError('No actual loudness report')
 q=json.loads(parts[-1]);return {k:float(q[k]) for k in ('input_i','input_tp','input_lra')}
def actual_media(m,path,r=None,evidence_dir=None,expected_resolution=PREVIEW):
 r=r or Report();n=m['frames'];p=ffprobe(path);v=next((s for s in p['streams'] if s['codec_type']=='video'),None);a=next((s for s in p['streams'] if s['codec_type']=='audio'),None)
 if not r.require(v and (v['width'],v['height'])==tuple(expected_resolution) and rate(v['r_frame_rate'])==FPS and int(v.get('nb_read_frames',-1))==n and a is not None,'MEDIA_FORMAT','animatic',f'full actual {expected_resolution[0]}x{expected_resolution[1]}/24fps every frame + original timed voice required'):return r
 duration=float(p['format']['duration'])
 if abs(duration-n/FPS)>.15:r.bad('MEDIA_DURATION','animatic','actual mux duration differs from word-clock')
 x=decode(path,64,112)
 if not r.require(len(x)==n,'MEDIA_DECODE','animatic','every encoded frame must decode'):return r
 x=x[:,:round(112*.73)].astype(np.float32)/255
 d=np.mean(abs(x[1:]-x[:-1]),axis=(1,2,3));peaks=cut_peaks(d);planned=[s['start'] for s in m['shots'][1:]]
 matches={f for f in planned if any(abs(f-q)<=2 for q in peaks)}
 if planned and len(matches)/len(planned)<MIN_CUT_DETECTION:r.bad('ACTUAL_CUTS','animatic',f'only {len(matches)}/{len(planned)} declared hard cuts observed (near-identical cuts are not cinematic progress)')
 candidates=[q for q in peaks if not any(abs(q-f)<=2 for f in planned)]
 cues=[e['frame'] for e in m['events']]+[st['frame'] for rt in m['routes'] for st in rt['stations']]
 unexpected=[q for q in candidates if d[q-2]>.18 and not any(abs(q-f)<=4 for f in cues)]
 if unexpected:r.bad('UNPLANNED_STRONG_TRANSITION','animatic',str(unexpected[:20]))
 lookback=max(1,round(.15*FPS));diff=np.mean(abs(x[lookback:]-x[:-lookback]),axis=(1,2,3))
 keep=np.ones(len(diff),bool)
 for f in sorted(set(planned+peaks)):
  keep[max(0,f-lookback-4):min(len(keep),f+4)]=False
 motion=diff[keep]
 if not len(motion):r.bad('MOTION_MISSING','animatic','no measurable intra-shot movement window');return r
 median_motion=float(np.median(motion));nearstatic=float(np.mean(motion<.01))
 if (median_motion<MIN_INTRASHOT_MAD or nearstatic>MAX_NEAR_STATIC) and not r.exc(m,'low_motion','episode'):
  r.bad('LOW_ACTUAL_MOTION','episode',f'actual 150ms RGB MAD median={median_motion:.4f}, near-static={nearstatic:.1%}; reference 0.026–0.068, legacy EP2 .00785')
 # Every unplanned continuous static spell longer than 3 seconds fails. Long deliberate holds need scoped evidence.
 for s in m['shots']:
  aa=s['start']-1;bb=s['end']-lookback;dd=diff[max(0,aa):max(0,bb)]
  if len(dd)>=3*FPS and np.convolve((dd<.008).astype(int),np.ones(3*FPS,dtype=int),'valid').max()==3*FPS and not r.exc(m,'long_shot',s['id']):r.bad('STATIC_PIXELS',s['id'],'actual 3s static spell in rendered image')
 if not (any(f<=int(1.5*FPS)+1 for f in peaks) or (len(diff)>0 and float(np.max(diff[:max(1,int(1.5*FPS)-lookback)]))>=.035)) and not r.exc(m,'quiet_opening','episode'):
  r.bad('OPENING','episode','actual cut or strong non-caption movement missing in first 1.5s')
 mids=[(s['start']+s['end'])//2 for s in m['shots']];near=[]
 for i,f in enumerate(mids):
  if i==0:continue
  dd=[float(np.mean(abs(x[f-1]-x[g-1]))) for g in mids[:i]];j=int(np.argmin(dd))
  if dd[j]<DUPLICATE_MAD and m['shots'][i].get('callback_of')!=m['shots'][j]['id']:
   near.append({'shot':m['shots'][i]['id'],'previous':m['shots'][j]['id'],'mad':round(dd[j],5)})
 if len(near)/max(1,len(mids))>MAX_REPEATED_COMPOSITION and not r.exc(m,'repeat_composition','episode'):
  r.bad('REPEATED_RENDERED_COMPOSITION','episode',f'{len(near)}/{len(mids)} nearly identical actual midpoint frames; {near[:8]}')
 # Adjacent picture nearly unchanged is especially harmful; don't permit repeated jump masquerading as cut.
 for q in near:
  ids=[s['id'] for s in m['shots']]
  if ids.index(q['shot'])-ids.index(q['previous'])==1 and not r.exc(m,'repeat_composition',q['shot']):r.bad('ADJACENT_REPEAT',q['shot'],str(q))
 Y=x@np.array([.2126,.7152,.0722],dtype=np.float32);bright=Y.mean(axis=(1,2));sat=(x.max(axis=3)-x.min(axis=3))/np.maximum(x.max(axis=3),1e-6)
 black=[i+1 for i,b in enumerate(bright) if b<.025 and not any(e['kind']=='black' and abs(e['frame']-(i+1))<=1 for e in m['events'])]
 flash=[i+2 for i in range(len(d)-1) if d[i]>.15 and d[i+1]>.15 and float(np.mean(abs(x[i]-x[i+2])))<.04 and not any(e['kind']=='flash' and abs(e['frame']-(i+2))<=1 for e in m['events'])]
 if black and not r.exc(m,'black_frame','episode'):r.bad('BLACK_FRAME','animatic',str(black[:20]))
 if flash and not r.exc(m,'flash','episode'):r.bad('UNPLANNED_FLASH','animatic',str(flash[:20]))
 audio=loudness(path)
 proc=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-vn','-af','silencedetect=noise=-45dB:d=1.2','-f','null','-'],capture_output=True,text=True,check=True)
 silence=[float(x) for x in re.findall(r'silence_duration:\s*([0-9.]+)',proc.stderr)]
 audio['silence_intervals_sec']=silence
 if any(x>2.0 for x in silence) and not r.exc(m,'audio_level','silence'):r.bad('UNPLANNED_SILENCE','animatic',str(silence)+'; deliberate silence needs scoped reason and review')
 if not (-18<=audio['input_i']<=-12 and audio['input_tp']<=-.8) and not r.exc(m,'audio_level','episode'):
  r.bad('AUDIO_LOUDNESS','animatic',str(audio)+'; target -15 LUFS, true peak <=-1.5 dBTP (small tolerance)')
 bounds=[1,*peaks,n+1];seg=[(b-a)/FPS for a,b in zip(bounds,bounds[1:])]
 r.metrics.update({'preview_sha256':sha(path),'frames_decoded':len(x),'resolution':list(expected_resolution),'fps':FPS,'actual_strong_transitions':len(peaks),'planned_cuts':len(planned),'matched_cuts':len(matches),'cut_peak_frames':peaks,'median_detected_segment':float(statistics.median(seg)),'strong_transitions_per_minute':len(peaks)/(n/FPS)*60,'intrashot_mad_150ms_median':median_motion,'near_static_fraction':nearstatic,'near_duplicate_midframes':near,'mean_brightness':float(bright.mean()),'median_saturation':float(np.median(sat.mean(axis=(1,2)))),'black_frames':black,'flash_frames':flash,'loudness':audio,'duration':duration})
 if evidence_dir is not None:make_sheets(m,path,evidence_dir)
 return r
def make_sheets(m,path,out):
 out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
 shots=m['shots'];groups=[[s['start'],(s['start']+s['end'])//2,s['end']] for s in shots]
 opening=list(range(1,min(m['frames'],3*FPS)+1,FPS//4));stations=sorted({x['frame'] for r in m['routes'] for x in r['stations']}|{e['frame'] for e in m['events']}|{f for e in m['exceptions'] for f in e['evidence_frames']})
 sel=sorted(set(opening+stations+[f for g in groups for f in g]));frames=decode(path,270,480,sel)
 if len(frames)!=len(sel):raise RuntimeError('actual frame extraction failed')
 pics={f:Image.fromarray(x) for f,x in zip(sel,frames)};files=[]
 def sheet(rows,name):
  ncol=max(len(a) for a in rows);w,h=135,240
  im=Image.new('RGB',(ncol*(w+9)+9,len(rows)*(h+28)+9),'#19232d');dr=ImageDraw.Draw(im)
  for r,row in enumerate(rows):
   for c,(f,label) in enumerate(row):
    x=9+c*(w+9);y=9+r*(h+28);im.paste(pics[f].resize((w,h),Image.Resampling.LANCZOS),(x,y));dr.text((x,y+h+3),f'{label} / f{f}', fill='white')
  q=out/name;im.save(q,quality=90);files.append({'file':q.name,'sha256':sha(q),'frames':[f for row in rows for f,_ in row]})
 for i in range(0,len(shots),6):
  sheet([[(f,shots[j]['id']) for f in groups[j]] for j in range(i,min(i+6,len(shots)))],f'shots-{i//6:03d}.jpg')
 if stations:
  for i in range(0,len(stations),18):sheet([[(f,'station/event') for f in stations[k:k+6]] for k in range(i,min(i+18,len(stations)),6)],f'cues-{i//18:03d}.jpg')
 sheet([[(f,'opening') for f in opening[k:k+6]] for k in range(0,len(opening),6)],'opening-025s.jpg')
 write(out/'evidence.json',{'preview_sha256':sha(path),'actual_frame_numbers':sel,'actual_frame_rgb_sha256':{str(f):hashlib.sha256(x.tobytes()).hexdigest() for f,x in zip(sel,frames)},'files':files})
