"""Transcribe 16k PCM, align ASR tokens with exact script text and output word times."""
import argparse,difflib,json,re,subprocess,sys,unicodedata
from pathlib import Path
def tokens(text):return re.findall(r"[^\W_]+(?:[-'’][^\W_]+)*",text,flags=re.UNICODE)
def norm(s):return unicodedata.normalize('NFC',s).casefold().strip()
def align(script,heard):
 exact=tokens(script);rows=[]
 for w in heard:
  words=tokens(w['word'])
  for i,word in enumerate(words):
   start=float(w['start']);end=float(w['end'])
   rows.append({'word':word,'start':start+(end-start)*i/max(len(words),1),'end':start+(end-start)*(i+1)/max(len(words),1)})
 matcher=difflib.SequenceMatcher(None,[norm(x) for x in exact],[norm(x['word']) for x in rows],autojunk=False);out=[];unmatched=[]
 for tag,i,j,k,l in matcher.get_opcodes():
  if tag=='equal':
   out.extend({'word':exact[i+n],'start':round(rows[k+n]['start'],3),'end':round(rows[k+n]['end'],3),'script_index':i+n} for n in range(j-i))
  elif i!=j:unmatched.extend({'index':x,'word':exact[x]} for x in range(i,j))
 if unmatched:raise ValueError(f'Chưa khớp {len(unmatched)} từ; cần sửa ASR/giọng trước khi cắt. Không tự bịa timestamp: '+str(unmatched[:12]))
 return out
def transcribe(audio,model,language):
 import numpy as np
 try:from faster_whisper import WhisperModel
 except ImportError:raise RuntimeError('Cài faster-whisper (03_audio/README.md) trước, không giả timestamp.')
 pcm=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(audio),'-ar','16000','-ac','1','-f','f32le','-'])
 speech=np.frombuffer(pcm,dtype=np.float32);m=WhisperModel(model,device='cpu',compute_type='int8');segments,_=m.transcribe(speech,language=language,word_timestamps=True)
 return [{'word':w.word,'start':w.start,'end':w.end} for s in segments for w in s.words]
def main():
 p=argparse.ArgumentParser();p.add_argument('audio',type=Path,nargs='?');p.add_argument('--script',type=Path,default=Path('02_script/script_v1.md'));p.add_argument('--out',type=Path,default=Path('03_audio/narration_words.json'));p.add_argument('--transcript-fixture',type=Path,help='Chỉ test kỹ thuật, không dùng cho sản phẩm');p.add_argument('--model',default='small');p.add_argument('--language',default='vi');a=p.parse_args()
 script=a.script.read_text(encoding='utf8').strip()
 if a.transcript_fixture:heard=json.loads(a.transcript_fixture.read_text(encoding='utf8'));print('TEST FIXTURE, không phải ASR thật')
 elif a.audio:heard=transcribe(a.audio,a.model,a.language)
 else:p.error('Cần file ghi âm MP3/WAV thật')
 out=align(script,heard);a.out.parent.mkdir(exist_ok=True,parents=True);a.out.write_text(json.dumps(out,ensure_ascii=False,indent=2));print(f'Khớp {len(out)}/{len(tokens(script))} từ.')
if __name__=='__main__':main()
