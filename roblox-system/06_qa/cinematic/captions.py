"""Write/check the episode's original actual voice clock, one word once; no source sample lyrics."""
import pathlib,re
def stamp(x):
 ms=int(round(float(x)*1000));h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000);return f'{h:02}:{m:02}:{s:02},{ms:03}'
def expected(words):
 return '\n\n'.join(f"{i+1}\n{stamp(w.get('s',w.get('start')))} --> {stamp(w.get('e',w.get('end')))}\n{w.get('w',w.get('word'))}" for i,w in enumerate(words))+'\n'
def emit(words,out):
 pathlib.Path(out).write_text(expected(words),encoding='utf-8')
def verify(words,path):
 return pathlib.Path(path).read_text(encoding='utf-8').replace('\r\n','\n').strip()==expected(words).strip()
