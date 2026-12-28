"""Resolve approved spoken words to frame-accurate cuts and caption events, 24fps."""
import argparse,csv,json,math,re
from pathlib import Path
FPS=24
def resolve(words,shots,fps=FPS):
 if not words or not shots:raise ValueError('Thiếu word times/shotlist.')
 if not 1<=fps<=120:raise ValueError('fps không hợp lệ')
 for i,w in enumerate(words):
  if w['start']<0 or w['end']<w['start'] or i and w['start']<words[i-1]['start']:raise ValueError('Word times không tăng dần')
 starts=[]
 for shot in shots:
  matches=[x for x in words if x['word'].casefold()==shot['cut_on_word'].casefold()]
  n=int(shot.get('occurrence') or 1)
  if n<1 or n>len(matches):raise ValueError(f"Từ mốc {shot['cut_on_word']}#{n} không có trong audio")
  t=matches[n-1]['start']+float(shot.get('offset_s') or 0)
  starts.append(max(1,round(t*fps)+1))
 if starts[0]!=1:raise ValueError('Shot đầu phải bắt đầu frame 1.')
 if any(a>=b for a,b in zip(starts,starts[1:])):raise ValueError('Mốc cắt trùng/không theo thứ tự.')
 last=max(math.ceil(words[-1]['end']*fps),starts[-1])
 resolved=[]
 for i,s in enumerate(shots):
  fr=starts[i];end=starts[i+1]-1 if i+1<len(starts) else last
  if end<fr:raise ValueError('Shot rỗng.')
  resolved.append({**s,'frame_in':fr,'frame_out':end,'last_pose_frame':max(fr,end-1)})
 return {'fps':fps,'frames':last,'shots':resolved,'captions':[{'word':w['word'],'frame_in':max(1,round(w['start']*fps)+1),'frame_out':max(1,math.ceil(w['end']*fps)),'start_s':w['start'],'end_s':w['end']} for w in words]}
def srt_timestamp(t):
 m=round(t*1000);h,m=divmod(m,3600000);n,m=divmod(m,60000);s,m=divmod(m,1000);return f'{h:02}:{n:02}:{s:02},{m:03}'
def make_captions(plan,out):
 out.write_text('\n'.join(f"{i+1}\n{srt_timestamp(w['start_s'])} --> {srt_timestamp(w['end_s'])}\n{w['word']}\n" for i,w in enumerate(plan['captions'])),encoding='utf8')
def main():
 p=argparse.ArgumentParser();p.add_argument('--words',type=Path,default=Path('03_audio/narration_words.json'));p.add_argument('--shots',type=Path,default=Path('02_script/shotlist.csv'));p.add_argument('--out',type=Path,default=Path('05_output/plan.json'));p.add_argument('--fps',type=int,default=24);a=p.parse_args();plan=resolve(json.loads(a.words.read_text()),list(csv.DictReader(a.shots.open(encoding='utf8'))),a.fps)
 a.out.parent.mkdir(exist_ok=True);a.out.write_text(json.dumps(plan,ensure_ascii=False,indent=2));make_captions(plan,a.out.with_suffix('.srt'));print(plan['frames'],'frames',len(plan['shots']),'shots')
if __name__=='__main__':main()
