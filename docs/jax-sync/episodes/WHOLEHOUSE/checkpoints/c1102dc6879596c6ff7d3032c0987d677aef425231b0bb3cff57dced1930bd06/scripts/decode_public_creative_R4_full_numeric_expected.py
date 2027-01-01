"""Reassemble exact readable numeric public-only expected witness shards; no source frame/native file."""
import sys,json,hashlib,pathlib
d=pathlib.Path(sys.argv[1]);dst=pathlib.Path(sys.argv[2]);h=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads((d/'manifest.json').read_text())
assert m['schema']=='WH-creative-R4-full453-readable-numeric-shards-v1' and m['original_sha256']=='29a2d857227801c32e61559bdc87c3f82631827ae2d3bac5603483b5f732a41f'
assert not dst.exists();bs=[]
for i,row in enumerate(m['parts']):
 assert row['file']==f'full453-numeric-{i:03}.txt'
 x=(d/row['file']).read_bytes();assert len(x)==row['bytes'] and h(x)==row['sha256'];bs.append(x)
b=b''.join(bs);assert len(b)==m['bytes'] and h(b)==m['original_sha256'];q=json.loads(b)
assert q['schema']=='WH-current-R4-full453-native-expected-numeric-public-safe-v1' and q['actual_target_frame_count']==453 and len(q['actual_current_native_expected_rows_453'])==453 and [r['ordinal'] for r in q['actual_current_native_expected_rows_453']]==list(range(453))
assert q['actual_output_size']==[360,640] and q['actual_fps']=='60/1' and q['actual_time_base']=='1/60000' and q['actual_review_spp']==8 and q['actual_no_source_story_text_or_source_frame_data']
dst.write_bytes(b);print('Actual readable exact expected current numeric full453',h(b),len(b))
