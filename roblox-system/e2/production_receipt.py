"""Validate the approved one-pass production request against actual Actions still artifact bytes.
The owner delegated review, not a fictional claim the owner personally watched a frame.
"""
import sys,json,hashlib,zipfile,pathlib,math
E=pathlib.Path(__file__).resolve().parent
def main():
 r=json.loads((E/'production-request.json').read_text());run=json.loads(pathlib.Path('/tmp/golden-run.json').read_text());assert r['review_authority']=='user_delegated_one_round' and r['look_revision']==2 and not r['owner_personally_reviewed'];assert r['independent_reviewer']=='environment_style_research' and r['allow_motion_in_parallel'] and r['native']==[1080,1920,24]
 assert run['id']==r['golden_run_id'] and run['head_branch']=='roblox/episode-02-door' and run['head_sha']==r['golden_commit'] and run['path']=='.github/workflows/episode02-golden.yml'
 assert run['status']=='in_progress' or run['conclusion']=='success'
 z=zipfile.ZipFile('/tmp/golden-stills.zip');data=json.loads(z.read('geometry.json'));assert data['no_people'] and data['actual_clay_to_beauty_linear_rgb_mean_abs']>.018 and data['commit']==r['golden_commit'] and z.read('commit.txt').decode().strip()==r['golden_commit']
 for k,v in r['stills_sha256'].items():assert hashlib.sha256(z.read(k)).hexdigest()==v
 assert set(r['checks'])=={f'FR-{i:03d}' for i in range(1,13)}
 assert r['checks']['FR-005'].startswith('N/A') and all(r['checks'][f'FR-{i:03d}'].startswith('PASS') for i in [1,2,3,4,6,7,8,9,10])
 p=json.loads((E/'cue/plan.json').read_text());chunks=[];step=72
 for i,shot in enumerate(p['shots'],1):
  n=shot['frame_out']-shot['frame_in']+1
  for low in range(1,n+1,step):chunks.append({'part':len(chunks),'shot':i,'first':low,'last':min(n,low+step-1),'frames':n})
 assert sum(c['last']-c['first']+1 for c in chunks)==p['frames'];print('matrix='+json.dumps({'include':chunks},separators=(',',':')))
if __name__=='__main__':main()
