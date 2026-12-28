import json,sys
from pathlib import Path
p=json.loads((Path(__file__).resolve().parent.parent/'data/plan.json').read_text());bits=[];head=[]
for j,s in enumerate(p['shots'],1):
 fr,en=s['frame_in'],s['frame_out'];length=en-fr+1
 # Chia đều trên runner CPU: không để riêng đuôi chỉ 1-2 frame; 40 frame/chunk tối đa.
 n=(length+39)//40
 for k in range(n):
  lo=fr+length*k//n;hi=fr+length*(k+1)//n-1;obj=dict(shot=j,lo=lo,hi=hi,label=f'S{j:02}-{lo:05}')
  (head if j==1 else bits).append(obj)
assert sum(o['hi']-o['lo']+1 for o in bits+head)==p['frames'];print('others='+json.dumps(dict(include=bits),separators=(',',':')));print('first='+json.dumps(dict(include=head),separators=(',',':')))
