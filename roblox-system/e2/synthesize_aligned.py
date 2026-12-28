"""Local licensed Vietnamese neural TTS. Exact audible clip onsets used as cut anchors."""
import argparse,json,re,wave,hashlib
from pathlib import Path
import numpy as np
from piper_tts import PiperVoice,SynthesisConfig
NUM={4:'bốn',20:'hai mươi',200:'hai trăm',840:'tám trăm bốn mươi',10:'mười',11:'mười một',48:'bốn mươi tám',9:'chín',40:'bốn mươi',55:'năm mươi lăm',59:'năm mươi chín'}
def normalize_spoken(v):
 return re.sub(r'\b\d+\b',lambda m:NUM.get(int(m.group()),m.group()),v)
def lines(path):
 s=path.read_text(encoding='utf8').split('## Lời kể (bản gốc tiếng Việt, chưa khóa timing)')[1].split('## Shot stations')[0].strip()
 items=[]
 for n,p in enumerate(s.split('\n\n'),1):
  # Keep printed script exact; normalize numerals only for TTS pronunciation.
  for i,part in enumerate(re.split(r'(?<=[.!?])\s+',p.strip()),1):
   if part.strip():items.append({'paragraph':n,'sentence':i,'text':part.strip(),'spoken':normalize_spoken(part.strip())})
 return items
def sentence_clock(v,text,config):
    words=re.findall(r"[^\W_]+(?:[-'’][^\W_]+)*",text)
    offset=0;groups=[];pcm=[]
    for c in v.synthesize(text.lower(),syn_config=config,include_alignments=True):
        if c.phoneme_alignments is None: raise ValueError("Thiếu phoneme alignment")
        p=offset;start=None;end=None
        def flush():
            nonlocal start,end
            if start is not None: groups.append((int(start),int(end)))
            start=end=None
        for a in c.phoneme_alignments:
            q=p+int(a.num_samples);symbol=a.phoneme
            if symbol in (' ','^','$','_'): flush()
            elif symbol not in ('.','!',',','?',';',':','“','”','"'):
                if start is None:start=p
                end=q
            p=q
        flush()
        if abs((p-offset)-len(c.audio_int16_array))>256:raise ValueError('Số mẫu alignment không khớp WAV.')
        pcm.append(c.audio_int16_array);offset+=len(c.audio_int16_array)
    if len(words)!=len(groups):raise ValueError(f'Mismatch {len(words)} text vs {len(groups)} phonetic groups: '+text)
    return np.concatenate(pcm),[dict(word=w,start_sample=s,end_sample=e) for w,(s,e) in zip(words,groups)]

def synth(model,script,out):
 voice=PiperVoice.load(str(model),include_alignments=True);out.mkdir(parents=True,exist_ok=True)
 items=lines(script);pcm=[];cursor=0;sr=voice.config.sample_rate;word_rows=[]
 for i,row in enumerate(items,1):
  beat=row['paragraph'];speed=.92 if beat<7 else .95 if beat<13 else .9 if beat<18 else .94
  config=SynthesisConfig(length_scale=speed,noise_scale=.50,noise_w_scale=.333,normalize_audio=True)
  y,ws=sentence_clock(voice,row['spoken'],config)
  # Trim only model padding outside aligned phonetic speech; translate exact samples.
  l=max(0,ws[0]['start_sample']-int(.035*sr));r=min(len(y),ws[-1]['end_sample']+int(.075*sr))
  y=y[l:r]
  start=cursor/sr;row['word_index']=len(word_rows)
  for w in ws:
   word_rows.append({'word':w['word'],'start':round((cursor+w['start_sample']-l)/sr,6),'end':round((cursor+w['end_sample']-l)/sr,6),'utterance':f'L{i:03}'})
  pcm.append(y);cursor+=len(y);end=cursor/sr
  row.update(id=f'L{i:03}',start=round(start,5),end=round(end,5),samples=len(y))
  # A genuine sample count, not an estimate from text length.
  pause=int(sr*(.11 if i<len(items) and items[i]['paragraph']==beat else .20))
  pcm.append(np.zeros(pause,dtype=np.int16));cursor+=pause
 signal=np.concatenate(pcm)
 wav=out/'narration.wav'
 with wave.open(str(wav),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(sr);f.writeframes(signal.tobytes())
 (out/'segments.json').write_text(json.dumps({'model':'vi_VN-vais1000-medium','model_card':'https://huggingface.co/rhasspy/piper-voices/blob/main/vi/vi_VN/vais1000/medium/MODEL_CARD','timing_source':'actual Piper phoneme-alignments and PCM sample boundaries','sample_rate':sr,'duration':len(signal)/sr,'sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),'segments':items},ensure_ascii=False,indent=2))
 (out/'words.json').write_text(json.dumps(word_rows,ensure_ascii=False,indent=2),encoding='utf8')
 (out/'spoken.txt').write_text(' '.join(row['spoken'] for row in items),encoding='utf8')
 print('VOICE',len(items),'utterances',len(word_rows),'exact aligned syllables',len(signal)/sr,'seconds',str(wav),flush=True)
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',type=Path,required=True);p.add_argument('--script',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();synth(a.model,a.script,a.out)
if __name__=='__main__':main()
