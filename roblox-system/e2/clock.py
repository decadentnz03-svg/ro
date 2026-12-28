"""Build all 25 paragraph stations with real word timing using the shared resolver."""
import json,re,sys,math,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E.parent/'02_script'));sys.path.insert(0,str(E.parent/'03_audio'))
from resolve_plan import resolve,make_captions
from align_words import align,tokens
def create(directory):
 row=json.loads((directory/'segments.json').read_text());ww=json.loads((directory/'words.json').read_text());ss=row['segments'];norm=(directory/'spoken.txt').read_text()
 # shared validator: exact normalized narration, no interpolation of missing syllables
 w=align(norm,ww);assert len(w)==len(ww)
 stages=['birthday-home','closed-door','bakery-golf-game','door-rules','minh-bedroom','abandoned-station','clock-benches','grandpa-memory','classmates','840-sign','snow-cut','stranded-school','failed-doors','cold-classroom','geographic-clue','classroom-door','door-opens','teacher','minh-route','evacuation','rescue-arrives','unhook-knob','spring-restoration','binh-returns','pastry-payoff'];shots=[];wi=0
 for ix,s in enumerate(ss):
  i=s['word_index'];word=ww[i]['word'];occ=sum(x['word'].lower()==word.lower() for x in ww[:i+1]);shots.append({'shot':f"EP2_S{ix+1:02}",'cut_on_word':word,'occurrence':occ,'offset_s':-ww[0]['start'] if ix==0 else 0,'place':stages[s['paragraph']-1],'sentence':s['id'],'spoken':s['text']})
 plan=resolve(ww,shots,24);(directory/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));make_captions(plan,directory/'word-clock.srt')
 # Local preview clause: actual syllable "vặn" drives hinge pull.
 c=ss[1];before=ss[2]['word_index'];start=c['start'];end=c['end'];rr=ww[c['word_index']:before];assert any(w['word'].casefold()=='vặn' for w in rr)
 n=round((end-start)*24);v=next(round((x['start']-start)*24)+1 for x in rr if x['word'].casefold()=='vặn')
 data={'fps':24,'start_sec':start,'end_sec':end,'frames':n,'turn_frame':v,'text':c['text'],'segment':c['id'],'word_count':len(ww),'full_frames':plan['frames'],'line_count':len(ss),'duration':row['duration'],'full_sha256':row['sha256'],'timing':'Phoneme spans read from the TTS acoustic model (samples); exact shared align+resolve verification; no guessed word starts.'}
 assert 10<v<n-10; (directory/'preview-cue.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));print(data)
if __name__=='__main__':create(Path(sys.argv[1]))
