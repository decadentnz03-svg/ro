"""Actual structural extracts of old publicly committed production plans.
Do not fabricate missing evaluated camera/route data or promote these to new manifests.
"""
import argparse,statistics
from collections import Counter,defaultdict
from gate import *
def audit(x):
 r=Report();rows=x['shots'];n=x['frames'];fps=x['fps']
 r.metrics['source_commit']=x['source_commit'];r.metrics['source_sha256']=x['source_sha256'];r.metrics['shots']=len(rows);r.metrics['frames']=n;dur=[(q['frame_out']-q['frame_in']+1)/fps for q in rows]
 r.metrics['median_shot_sec']=statistics.median(dur);r.metrics['long_shot_time_share']=sum(d for d in dur if d>=3)/(n/fps)
 keys=set(x['original_top_keys']);shotkeys=set(x['original_shot_keys'])
 for name in ('places','entities','routes','beats','events','source_files'):
  if name not in keys:r.bad('LEGACY_MISSING_'+name.upper(),x['episode'],f'actual prior plan lacks {name}')
 for name in ('why','route','transition','subject','zone'):
  if name not in shotkeys:r.bad('LEGACY_SHOT_'+name.upper(),x['episode'],f'actual previous shot schema lacks {name}')
 if statistics.median(dur)>2.6:r.bad('LEGACY_CADENCE',x['episode'],'actual measured median shot longer than default 2.6s')
 if r.metrics['long_shot_time_share']>.30 and 'routes' not in keys:r.bad('LEGACY_LONG_STATIC_RISK',x['episode'],'many >3s shots without actual continuous station route evidence')
 if x.get('geometry_rows'):
  g={q['shot']:q for q in x['geometry_rows']};families=Counter();setups=Counter()
  for q,d in zip(rows,dur):
   z=g[q['shot']];families[z['set']]+=d;setups[(z['set'],z['setup'])]+=1
  r.metrics['physical_set_time_share']={k:round(v/(n/fps),4) for k,v in families.items()};r.metrics['repeated_setup_groups']={str(k):v for k,v in setups.items() if v>1}
  if max(families.values())/(n/fps)>.45:r.bad('LEGACY_DOMINANT_SET',x['episode'],'actual shared physical set dominates timeline, no evaluated zone/route review')
  if any(v>1 for v in setups.values()):r.bad('LEGACY_REPEATED_SETUP',x['episode'],'actual old geometry report repeats set+setup; missing camera/subject pose proof')
  if x.get('geometry_sample_count',0)<int(n/fps*2):r.bad('LEGACY_INSUFFICIENT_SAMPLE',x['episode'],'3 still samples/shot are not .5s complete evaluated projections')
 if 'view' in shotkeys:
  count=Counter(z.get('view') for z in rows);r.metrics['view_presets']=dict(count);r.metrics['camera_ids']=len({z.get('camera') for z in rows})
  if max(count.values())>2 and 'routes' not in keys:r.bad('LEGACY_PRESET_ONLY',x['episode'],'many unique camera names share same view preset without actual travel/shot signature telemetry')
  for fam,places in x.get('known_shared_source_family',{}).items():
   share=sum(d for z,d in zip(rows,dur) if z['place'] in places)/(n/fps);r.metrics[fam+'_actual_source_time_share']=round(share,4)
   if share>.45:r.bad('LEGACY_DOMINANT_SET',fam,'source builder family shared across different named scene places')
 r.bad('LEGACY_NO_FULL_ANIMATIC_RECEIPT',x['episode'],'old structural report cannot prove actual full low-res media, pose/route/cut/geo/world and reviewed source packet')
 return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('fixture');p.add_argument('--out',required=True);a=p.parse_args();r=audit(load(a.fixture));write(a.out,r.obj());print(json.dumps(r.obj(),ensure_ascii=False));raise SystemExit(2 if r.errors else 0)
