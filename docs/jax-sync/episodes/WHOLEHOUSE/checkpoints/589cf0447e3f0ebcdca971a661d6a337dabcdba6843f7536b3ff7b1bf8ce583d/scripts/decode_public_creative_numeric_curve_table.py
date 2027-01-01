"""Decode readable numeric curve table only; require exact actual exported numeric bytes after reassembly. No native binary or source video dependency."""
import hashlib,json,sys
from pathlib import Path
D=Path(sys.argv[1]);out=Path(sys.argv[2]);M=json.loads((D/'manifest.json').read_text());h=lambda p:hashlib.sha256(p).hexdigest()
parts=[]
for item in M['text_shards']:
 p=(D/item['name']).resolve();assert p.is_relative_to(D.resolve());v=p.read_bytes();assert len(v)==item['bytes'] and h(v)==item['sha256'];parts.append(v)
blob=b''.join(parts);assert len(blob)==M['readable_curve_table_bytes'] and h(blob)==M['readable_curve_table_sha256']
K=json.loads(blob);assert K['encoding']=='WHOLEHOUSE-exact-readable-numeric-curve-table-v1' and K['actual_original_raw_numeric_sha256']==M['actual_original_raw_numeric_sha256']
Q=K['payload'];T=K['exact_key_table']
for row in Q['numeric_additive_objects']:
 for block in [row,row.get('data',{})]:
  for fc in block.get('animation',[]):
   t=T[fc['keys']['exact_key_table_index']]
   if t['kind']=='exact_explicit_keys':fc['keys']=t['keys']
   else:
    assert t['kind']=='exact_consecutive_float_frames_RLE'
    first=t['first'];k=[]
    for val,inter,count in t['runs']:
     assert isinstance(count,int) and 0<count<=453
     for _ in range(count):k.append([float(first+len(k)),val,inter])
    fc['keys']=k
raw=json.dumps(Q,separators=(',',':')).encode();assert h(raw)==M['actual_original_raw_numeric_sha256'] and len(raw)==M['actual_original_raw_numeric_bytes'] and len(Q['numeric_additive_objects'])==M['numeric_additive_object_count']==592 and Q['authored_independent_mesh_count']==5
assert not out.exists();out.write_bytes(raw);print('ACTUAL exact readable numeric table decoded',len(raw),h(raw),flush=True)
