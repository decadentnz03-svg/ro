"""Exact data-only actual all149 Dad face scope, no render. Camera proof uses identical source native keys."""
import bpy,json,hashlib,math,types
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;N=Path(bpy.data.filepath);s=bpy.context.scene;O=bpy.data.objects;sc=types.SimpleNamespace();exec((p.parent.parent/'production-v1-system/style_collect.py').read_text().split('args=sys.argv[sys.argv.index')[0],sc.__dict__)
I=json.loads((p/'inventory.json').read_text());old=json.loads((p/'R13-actual-source-camera-retest.json').read_text());base=json.loads((p/'R14-Dad20-panel-proof.json').read_text());panel=O['Dad · genuine Misc20 source face surface'];H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();sha=H(N)
s.frame_set(1);d=bpy.context.evaluated_depsgraph_get();static={k:sc.art_state(O[k],d)for k,v in I['art'].items()if v['category']in ('set','environment')and O[k].type=='MESH'}
def geo(o,d):
 e=o.evaluated_get(d);m=e.to_mesh();v=[e.matrix_world@x.co for x in m.vertices];f=[tuple(x.vertices)for x in m.polygons];e.to_mesh_clear();return BVHTree.FromPolygons(v,f,all_triangles=False)
rows=[];face_rows=[];fails=[]
for n in range(149):
 s.frame_set(n+1);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();r=sc.cinematic_geometry(s,d,static,I['art']);oldcam=old['all149_actual_cinematic'][n]['cinematic']['camera']
 if r['camera']!=oldcam:fails.append({'n':n,'camera_changed':True})
 if r['camera_inside_closed_solid']or r['near_clip_geometry']:fails.append({'n':n,'inside':r['camera_inside_closed_solid'],'near':r['near_clip_geometry']})
 rows.append({'n':n,'source_ordinal':2*n,'source_pts':512*n,'cinematic':r})
 e=panel.evaluated_get(d);head=O['R6 | Head'].evaluated_get(d);err=max(abs(e.matrix_world[i][j]-head.matrix_world[i][j])for i in range(4)for j in range(4));visible=not e.hide_render
 if visible!=(84<=n<=117)or err>1e-6:fails.append({'n':n,'face_visibility':visible,'head_attachment_err':err})
 if visible:
  mesh=geo(panel,d);hits={k:len(mesh.overlap(geo(O[k],d)))for k in ('R6 | Head','Pal Hair | 63690008','Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt')}
  # Existing face panel covers same head surface; head seam is intended close adjacency. Hair occlusion can be intended; report exact rather than blanket PASS.
  if any(hits[k]for k in ('Left Arm | sculpt','Right Arm | sculpt','Left Hand | sculpt','Right Hand | sculpt')):fails.append({'n':n,'face_vs_distal_actor_overlap':hits})
  face_rows.append({'n':n,'source_ordinal':2*n,'source_pts':512*n,'head_attachment_max':err,'actual_mesh_candidates':hits})
(p/'R14-actual-source-camera-retest.json').write_text(json.dumps({'native_sha256':sha,'all149_actual_cinematic':rows,'failures':fails,'scope':'actual full149 unchanged R13 cameras, current face panel visibility and near/solid; no render'},indent=2)+'\n')
(p/'R14-actual-face-local-collision.json').write_text(json.dumps({'native_sha256':sha,'owner_Misc20_panel_packed_sha256':base['packed_sha256'],'face_rows':face_rows,'failures':fails},indent=2)+'\n')
print('R14 actual camera/face failures',fails,'face candidate rows',len(face_rows), 'maxes',{k:max(x['actual_mesh_candidates'][k]for x in face_rows)for k in face_rows[0]['actual_mesh_candidates']})
