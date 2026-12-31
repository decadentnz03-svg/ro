"""Real Blender native asset preview of original public CC0/CC BY models only.
Two orthographic views each; no source imagery or character rig in this recipe."""
from pathlib import Path
import bpy as b,sys,json,hashlib,math,datetime
from mathutils import Vector
q=Path(__file__).resolve().parent;arg=sys.argv[sys.argv.index('--')+1:];src,out=map(Path,arg);out.mkdir(parents=True,exist_ok=True)
manifest=json.load(open(q/'public-donor-manifest.json'));sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
rows=[]
def mesh_islands(data):
 parent=list(range(len(data.vertices)))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for e in data.edges:
  x,y=e.vertices;rx,ry=find(x),find(y)
  if rx!=ry:parent[rx]=ry
 groups={}
 for i in range(len(parent)):
  t=find(i);groups[t]=groups.get(t,0)+1
 return sorted(groups.values(),reverse=True)
for r in manifest['asset_records']:
 p=src/r['filename'];assert sha(p)==r['actual_verified_model_sha256']
 b.ops.wm.read_factory_settings(use_empty=True)
 S=b.context.scene;b.ops.import_scene.gltf(filepath=str(p))
 meshes=[o for o in S.objects if o.type=='MESH'];assert meshes
 b.context.view_layer.update();v=[o.matrix_world@Vector(x)for o in meshes for x in o.bound_box]
 lo=Vector((min(x.x for x in v),min(x.y for x in v),min(x.z for x in v)));hi=Vector((max(x.x for x in v),max(x.y for x in v),max(x.z for x in v)));ctr=(lo+hi)*.5
 dim=hi-lo;span=max(dim);assert span>0
 actual={'id':r['id'],'input_sha256':sha(p),'original_native_import_dimensions':list(dim),'original_native_mesh_objects':[{'name':o.name,'vertex_count':len(o.data.vertices),'poly_count':len(o.data.polygons),'material_names':[x.name for x in o.data.materials if x],'actual_mesh_disconnected_island_vertex_counts':mesh_islands(o.data)[:80]}for o in meshes],'actual_render_frames':[]}
 # Keep GLB imported geometry/texture topology exactly; normalize only camera distances and scene light energy.
 # Ground in original file world and physically placed neutral backdrop.
 def mat(n,c):
  m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.82;return m
 b.ops.mesh.primitive_plane_add(size=span*8,location=(ctr.x,ctr.y,lo.z-span*.003));plane=b.context.object;plane.name='Neutral physical preview plane';plane.data.materials.append(mat('Neutral stage only',(.33,.38,.43)))
 wd=b.data.worlds.new('Gallery neutral world');wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(.20,.24,.29,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.55;S.world=wd
 def light(n,v,e,s):
  d=b.data.lights.new(n,'AREA');d.energy=e*span*span;d.size=s*span;o=b.data.objects.new(n,d);S.collection.objects.link(o);o.location=ctr+Vector(v)*span;o.rotation_euler=(ctr-o.location).to_track_quat('-Z','Y').to_euler()
 light('Neutral gallery key',(-1.7,-2.1,2.4),170,2.1);light('Neutral gallery fill',(2.0,-1.2,1.5),80,1.5);light('Neutral gallery rim',(0,2.0,2.2),110,1.8)
 cd=b.data.cameras.new('Actual asset preview camera');C=b.data.objects.new(cd.name,cd);S.collection.objects.link(C);S.camera=C;cd.type='ORTHO';cd.ortho_scale=span*1.55;cd.clip_start=max(.0001,span*.0001);cd.clip_end=max(1000.,span*30)
 S.render.engine='BLENDER_EEVEE_NEXT';S.eevee.taa_render_samples=16;S.eevee.use_shadows=True;S.render.resolution_x=420;S.render.resolution_y=420;S.render.resolution_percentage=100;S.render.image_settings.file_format='PNG'
 S.frame_set(0)
 for name,eye in [('front_3quarter',(2.3,-3.2,2.0)),('rear_side',(-2.8,3.0,1.45))]:
  C.location=ctr+Vector(eye)*span;C.rotation_euler=(ctr-C.location).to_track_quat('-Z','Y').to_euler();b.context.view_layer.update()
  f=out/(r['id']+'-'+name+'.png');S.render.filepath=str(f);b.ops.render.render(write_still=True)
  actual['actual_render_frames'].append({'view':name,'file':f.name,'actual_render_sha256':sha(f),'actual_saved_bytes':f.stat().st_size,'actual_image_resolution':[420,420]})
  print('ACTUAL NATIVE ORIGINAL ASSET RENDER',r['id'],name,sha(f),flush=True)
 rows.append(actual)
 (out/'actual-blender-gallery-receipt.json').write_text(json.dumps({'blender_actual_version':b.app.version_string,'actual_manifest_sha256':sha(q/'public-donor-manifest.json'),'actual_native_gallery_rows':rows,'actual_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Free public licensed donor assets only, no private source/rig; actual neutral native renders not scene approval.'},indent=2))
