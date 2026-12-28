"""Generate exact nonoverlapping native frame shards from the original word-clock plan."""
import json,sys
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_text());assert p['fps']==24 and p['frames']==3627
parts=[];idx=1
# First eight actual frames render as the reusable gate; no wasteful separate look video.
for sh in p['shots']:
 lo=max(9,sh['frame_in']);hi=sh['frame_out']
 while lo<=hi:
  end=min(hi,lo+39);parts.append(dict(index=idx,start=lo,end=end,shot=sh['shot']));lo=end+1;idx+=1
assert parts[0]['start']==9 and parts[-1]['end']==p['frames']
assert all(a['end']+1==b['start'] for a,b in zip(parts,parts[1:]))
print(json.dumps({'include':parts},separators=(',',':')))
