"""Replace only signed, self-reviewed native segments. Everything unrelated remains byte-for-byte unchanged."""
import sys,json,hashlib,subprocess,zipfile,os,shutil
from pathlib import Path
root,manifest,out=map(Path,sys.argv[1:4]);r=json.loads(manifest.read_text());before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('EP2_*.mp4')};assert len(before)==137
expected_shots={3,49}|set(json.loads((Path(__file__).parent/'school-technical-request.json').read_text())['scope'])
assert {x['shot'] for x in r['repairs']}==expected_shots and len(r['repairs'])==len(expected_shots),('Refuse obsolete partial receipt: missing verified technical fixes',expected_shots)
plan=json.loads((Path(__file__).parent/'cue/plan.json').read_text());used=set();records=[]
for fix in r['repairs']:
 assert fix['artifact_name']=={3:'EP02-repair-S03-complete',49:'EP02-repair-rescue-contact-complete',51:'EP02-repair-snow-contact-complete'}.get(fix['shot'],'EP02-repair-classroom-complete'),('Refuse superseded native repair',fix['shot'])
 assert fix.get('reviewed_by') and fix.get('native_visual_qc')=='PASS' and fix.get('reason') and fix.get('owner_personally_reviewed') is False
 rid=fix['run_id'];aid=fix['artifact_id'];repo=os.environ['GITHUB_REPOSITORY'];assert repo=='decadentnz03-svg/ro'
 run=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/runs/{rid}']));assert run['head_branch']=='roblox/episode-02-door' and run['head_sha']==fix['commit'] and run['conclusion']=='success'
 meta=json.loads(subprocess.check_output(['gh','api',f'repos/{repo}/actions/artifacts/{aid}']));assert meta['workflow_run']['id']==rid and not meta['expired'] and meta['name']==fix['artifact_name']
 local=Path('/tmp')/f'ep02-patch-{rid}-{aid}.zip'
 if not local.is_file():
  with local.open('wb') as w:subprocess.run(['gh','api',f'repos/{repo}/actions/artifacts/{aid}/zip'],stdout=w,check=True)
 if meta.get('digest'):assert meta['digest']=='sha256:'+hashlib.sha256(local.read_bytes()).hexdigest()
 with zipfile.ZipFile(local) as z:
  manifest_name=fix.get('manifest_member','replacement-manifest.json');assert manifest_name=='replacement-manifest.json' or manifest_name==f"replacement-manifests/EP2_S{fix['shot']:02}.json";q=json.loads(z.read(manifest_name));assert q['source_native_run']==r['source_full_run'] and q['source_native_commit']==r['source_commit'] and q['replacement_run']==rid and q['replacement_commit']==fix['commit']
  shot=fix['shot'];assert q['replace_shots']==[shot] and shot not in used;used.add(shot);tag=f'EP2_S{shot:02}';sh=plan['shots'][shot-1];assert (sh['frame_in'],sh['frame_out'])==(q['global_frame_in'],q['global_frame_out'])
  n=sh['frame_out']-sh['frame_in']+1;names={tag+f'-{j:04}.mp4' for j in range(1,n+1,36)};assert names=={k for k in q['sha256'] if k.endswith('.mp4')}
  for member in z.namelist():
   pp=Path(member)
   if pp.name in names and len(pp.parts)==1:dest=root/pp
   elif len(pp.parts)==2 and pp.parts[0]=='quality' and pp.name.startswith(tag+'-') and pp.suffix in {'.png','.jpg','.json'}:dest=root/pp
   else:continue
   assert dest.is_file(),('missing expected original slot',dest);b=z.read(member)
   if pp.suffix in ('.png','.mp4'):assert hashlib.sha256(b).hexdigest()==q['sha256'][pp.name]
   dest.write_bytes(b)
  records.append({'source_render_run':r['source_full_run'],'repair_run':rid,'artifact_id':aid,'shot':shot,'global_frames':[sh['frame_in'],sh['frame_out']],'clips':sorted(names),'reason':fix['reason']})
after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.glob('EP2_*.mp4')};modified={k for k in before if before[k]!=after[k]};assert set(before)==set(after) and modified==set(k for row in records for k in row['clips'])
out.write_text(json.dumps({'source':r['source_full_run'],'source_commit':r['source_commit'],'segments_total':len(after),'unchanged_segments':len(after)-len(modified),'changed_segments':sorted(modified),'verified_replacements':records,'result':'Only the explicitly audited native clips were substituted. No other scene was rerendered by this assembly.'},ensure_ascii=False,indent=2))
