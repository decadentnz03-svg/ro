"""Actual saved native geometry diagnostics, not rendering."""
import bpy as b,json,hashlib,sys
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view as P
from pathlib import Path
D=Path(__file__).resolve().parent.parent/'checkpoint';s=b.context.scene;O=b.data.objects
groups={'J':O['Redhead'],'S':O['SISTER03 · jüngere Schwester'],'D':O['DAD | R6'],'Dog':O['DOG03 · Hund']}
if O.get('Mom'):groups['M']=O['Mom']
def vis(o):return o.type=='MESH' and not o.hide_render and not o.hide_viewport
def bb(o,dg):h=o.evaluated_get(dg);return [h.matrix_world@V(v) for v in h.bound_box]
def bodypts(r,dg):return [v for o in r.children_recursive if vis(o) for v in bb(o,dg)]
def br(pts):return [[round(min(p[i]for p in pts),3),round(max(p[i]for p in pts),3)]for i in range(3)]
rows=[]
for n in list(range(0,140,5))+[41,42,57,58,81,82,114,115,139]:
 s.frame_set(n+1);b.context.view_layer.update();dg=b.context.evaluated_depsgraph_get();c=s.camera
 R={}
 for k,o in groups.items():
  vs=bodypts(o,dg);proj=[P(s,c,p)for p in vs];R[k]={'xyz':br(vs),'ndc':br(proj)}
  if k in ['J','S','D','Dog','M']:
   h={'J':'Redhead | Head','S':'Sister · rounded skin head','D':'R6 | Head','Dog':'Dog head','M':'Mom | Head'}[k];obs=O[h];p=bb(obs,dg);cen=sum(p,V((0,0,0)))/len(p);org=c.matrix_world.translation;d=cen-org
   hit,pt,no,i,who,mat=s.ray_cast(dg,org,d.normalized(),distance=d.length+.01)
   R[k]['head_ray']=who.name if hit else 'none';R[k]['head_ndc']=br([P(s,c,p0)for p0 in p])
 rows.append({'n':n,'camera':c.name,'actors':R})
(D/'preflight-bounds.json').write_text(json.dumps({'native_sha256':hashlib.sha256(Path(b.data.filepath).read_bytes()).hexdigest(),'scope':'actual reopened and evaluated body bounds, source framing/occlusion not yet locked or rendered','samples':rows},indent=2))
for n in [0,40,42,57,58,81,82,114,115,139]:
 row=next((r for r in rows if r['n']==n),None)
 if row:print(n,row['camera'],[(k,v['xyz'],v['ndc'][:2],v.get('head_ray'))for k,v in row['actors'].items()])
