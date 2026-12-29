"""Emit scoped classroom QA manifests from the actually rendered GitHub MP4/PNG files."""
from pathlib import Path
import hashlib,json,os,sys
E=Path(__file__).parent;req=json.loads((E/(sys.argv[2] if len(sys.argv)>2 else 'school-technical-request.json')).read_text());rows=json.loads((E/'cue/plan.json').read_text())['shots'];p=Path(sys.argv[1])
out=p/'replacement-manifests';out.mkdir(exist_ok=True)
for i in req['scope']:
 s=rows[i-1];tag=f'EP2_S{i:02}';n=s['frame_out']-s['frame_in']+1;clips=sorted(p.glob(tag+'-*.mp4'));assert [v.name for v in clips]==[tag+f'-{j:04}.mp4' for j in range(1,n+1,36)]
 images=sorted((p/'quality').glob(tag+'-native-*.png'));assert len(images)==3
 evidence=[json.loads(j.read_text()) for j in (p/'quality').glob(tag+'-*.json')];assert all(x['stage']==('station' if req['scope']==[49] else 'school') for x in evidence);assert sum(len(x['samples']) for x in evidence)==3
 h={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in clips+images};g={'source_native_run':req['source_native_run'],'source_native_commit':req['source_native_commit'],'replace_shots':[i],'global_frame_in':s['frame_in'],'global_frame_out':s['frame_out'],'replacement_run':int(os.environ['GITHUB_RUN_ID']),'replacement_commit':os.environ['GITHUB_SHA'],'sha256':h,'native_render_run':req.get('native_render_run',int(os.environ['GITHUB_RUN_ID'])),'native_render_commit':req.get('native_render_commit',os.environ['GITHUB_SHA']),'reason':req['reason']};(out/(tag+'.json')).write_text(json.dumps(g,indent=2))
print('Actual school scene replacements:',req['scope'],'in immutable GitHub native batch',os.environ['GITHUB_RUN_ID'])
