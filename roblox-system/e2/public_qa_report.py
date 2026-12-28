"""Summarise locally measured numeric geometry evidence; do not confuse it with GitHub image QA."""
import sys,json
from pathlib import Path
source,out=map(Path,sys.argv[1:]);rows=[];flags=[]
for i in range(1,60):
 f=source/f'EP2_S{i:02}.json'
 if not f.is_file():raise FileNotFoundError(f)
 d=json.loads(f.read_text());clear=[s['camera_path_clear_to_subject'] for s in d['samples']];eyes=d.get('eye_at_first')
 rows.append({'shot':d['shot']['shot'],'sentence':d['shot']['sentence'],'set':d['shot']['stage'],'setup':d['shot']['setup'],'frames':[d['global_frame_in'],d['global_frame_out']],'lens_mm':d['focal_mm'],'perspective':d['optics'],'start_mid_end_clear':clear,'first_surface':[v['first_surface'] for v in d['samples']]})
 if not all(clear):flags.append(d['shot']['shot'])
data={'scope':'Blender 4.3.2 geometry/line-of-sight and timing ONLY; the 177 numeric samples are not rendered stills and do not imply approval of the whole story.','environment_source':'the exact screened asset ZIPs as restored on GitHub, tested locally without rendering later places','shots':len(rows),'sample_count':sum(len(i['start_mid_end_clear']) for i in rows),'frame_count':sum(b['frames'][1]-b['frames'][0]+1 for b in rows),'geometry_warnings':flags,'real_visual_evidence':['https://github.com/decadentnz03-svg/ro/actions/runs/52363557837','https://github.com/decadentnz03-svg/ro/actions/runs/52366407093'],'outstanding':['first-place and voice approval','3 stills per remaining shot and motion review','native 1080×1920 entire film'],'per_shot':rows};out.write_text(json.dumps(data,ensure_ascii=False,indent=2));print('Geometry only:',data['shots'],data['sample_count'],data['frame_count'],flags)
