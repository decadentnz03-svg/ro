"""Readable 9:16 Vietnamese word-clock burn-in, independently typeset; no samples from reference."""
import json,sys
from pathlib import Path
def clock(t):
 n=round(t*100);h,n=divmod(n,360000);m,n=divmod(n,6000);s,n=divmod(n,100);return f'{h:d}:{m:02}:{s:02}.{n:02}'
def emit(p,out):
 w=json.loads(p.read_text());head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,DejaVu Sans,78,&H00FCFCFC,&H00FFFFFF,&H00191A1B,&H50111619,-1,0,0,0,100,100,0,0,1,6,2,2,72,72,318,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 lines=[]
 for i,row in enumerate(w):
  word=row['word'].replace('{','').replace('}','').replace('\\','');end=min(w[i+1]['start'],max(row['end'],row['start']+.065)) if i+1<len(w) else row['end'];hl=r'{\1c&H81A2FF&}' if word.casefold() in {'đồng','tuyết','tách','nắm','bánh','mét','ga'} else ''
  lines.append(f"Dialogue: 0,{clock(row['start'])},{clock(end)},Word,,0,0,0,,{hl}{word}")
 out.write_text(head+'\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':emit(Path(sys.argv[1]),Path(sys.argv[2]))
