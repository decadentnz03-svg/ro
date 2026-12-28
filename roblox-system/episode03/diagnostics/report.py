from PIL import Image,ImageStat,ImageChops
from pathlib import Path
import sys,json,hashlib
src=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True,parents=True);kinds=['clay','base','light','material','grade'];rows={};prev=None
for v in kinds:
 p=src/(v+'.png');q=json.loads((src/(v+'.json')).read_text());assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
 im=Image.open(p).convert('RGB');st=ImageStat.Stat(im);row={'sha256':q['sha256'],'mean_rgb':list(st.mean),'clay_node_count':q.get('clay_shader_slots_actually_edited'),'eye':q['eye'],'vfov':q['vfov'],'geometry':q['anchors_uv_0bottom']}
 if prev is not None:
  diff=ImageStat.Stat(ImageChops.difference(prev,im)).mean;mae=sum(diff)/3;row['rgb_MAE_vs_previous']=mae
  assert mae>(3.0 if v=='base' else .06),f'{v} ineffective A/B: {mae}'
 else:assert row['clay_node_count']>10
 rows[v]=row;prev=im.copy()
assert all(rows[v]['eye']==rows['grade']['eye'] and rows[v]['geometry']==rows['grade']['geometry'] for v in kinds)
(dest/'ab-verified.json').write_text(json.dumps(rows,indent=2));print('MEASURED_AB',[(k,round(v.get('rgb_MAE_vs_previous',0),3)) for k,v in rows.items()])
