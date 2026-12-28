"""Clock trực tiếp từ phoneme_id_samples của CHÍNH lần tổng hợp Piper."""
import sys,re,json,wave,os
from pathlib import Path
from piper_tts import PiperVoice,SynthesisConfig
import numpy as np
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
def main():
    model,script,out=sys.argv[1:4];out=Path(out);out.mkdir(exist_ok=True,parents=True)
    text=Path(script).read_text().split('## Lời kể')[1].split('\n',1)[1].split('## Shot stations')[0].strip()
    paragraphs=text.split('\n\n');v=PiperVoice.load(model,include_alignments=True)
    config=SynthesisConfig(length_scale=.87,sentence_silence=.09)
    sr=v.config.sample_rate
    clips=[];words=[];paras=[];offset=0
    for i,t in enumerate(paragraphs):
        clip,ws=sentence_clock(v,t,config);paras.append(len(words))
        words.extend(dict(word=w['word'],start=round((offset+w['start_sample'])/sr,6),end=round((offset+w['end_sample'])/sr,6)) for w in ws)
        clips.extend([clip,np.zeros(round(sr*.11),dtype=np.int16)]);offset+=len(clip)+len(clips[-1])
        print(i+1,len(ws),flush=True)
    with wave.open(str(out/'voice.wav'),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(np.concatenate(clips).tobytes())
    (out/'words.json').write_text(json.dumps(words,ensure_ascii=False))
    (out/'paragraphs.json').write_text(json.dumps(paras))
    print(len(words),offset/sr)
if __name__=='__main__':main()
