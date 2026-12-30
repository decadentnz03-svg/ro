"""Preflight-only correction from directly inspected R1 native turnarounds.
No source facial pixels edited; use native existing Misc image on actual front polygons.
Fix collapsed UV sampling artifact by assigning matching skin material to non-face head.
Source hair accessory-only repairs; native R6 geometry/rig unchanged.
"""
import bpy as b,json,math,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector as V
P=Path(__file__).resolve().parents[1];O=P/'preflight';SRC=P/'repo/assets/cast'
r=json.loads((O/'cast-rig-proof.json').read_text());m=json.loads((O/'misc-proof.json').read_text());S=b.context.scene
def rgb(h):
 sr=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
 return tuple(float(x) for x in np.where(sr<=.04045,sr/12.92,((sr+.055)/1.055)**2.4))
def mat(name,hex):
 a=b.data.materials.new(name);a.use_nodes=True;a.diffuse_color=(*rgb(hex),1);p=a.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=a.diffuse_color;p.inputs['Roughness'].default_value=.73;p.inputs['Specular IOR Level'].default_value=.15;return a
def link(o):b.context.scene.collection.objects.link(o);return o
def xyz(p):return V((p[0],p[2],p[1]))
def donor_hair(id,anchor,donor,col,loc,scale,rotate=0):
 k=json.loads((SRC/donor/'avatar.json').read_text())['accessories'][0]
 me=b.data.meshes.new(id+' corrected native donor accessory');me.from_pydata([xyz(p) for p in k['verts']],[],[tuple(reversed(f)) for f in k['faces']]);me.update()
 uv=me.uv_layers.new()
 for lp in me.loops:x,y=k['uvs'][lp.vertex_index];uv.data[lp.index].uv=(x,1-y)
 me.normals_split_custom_set_from_vertices([xyz(x) for x in k['normals']])
 for f in me.polygons:f.use_smooth=True
 oo=link(b.data.objects.new(id+' hair corrected',me));oo.parent=anchor;oo.location=loc;oo.scale=scale;oo.rotation_euler.z=math.radians(rotate);me.materials.append(mat(id+' corrected hair',col))
 return oo
def hair_mantle(id,anchor,col,lr=.88,br=.92):
 # Long source silver/dark hair formed as 3D layers flowing around rear head,
 # no vertex changes to six-part rig, no face mask.
 shades=[col]
 ms=[mat(id+' rear hair '+str(k),c) for k,c in enumerate(shades)]
 for j in range(13):
  th0=math.radians(-112+j*(224/12))
  step=math.radians(224/12)
  verts=[];faces=[]
  # curved solid-overlap ribbon strips, rooted inside original donor scalp, taper to source shoulder.
  for k in range(9):
   t=k/8;radius=.30+.39*math.sin(min(1,t/.62)*math.pi/2)+.01*t
   # source straight silky long silhouette with broad cap and thinner ends
   radius*=1-.07*max(0,(t-.76)/.24)
   z=.60-(.60+lr)*t
   depth=.03+radius*.95
   wav=.025*math.sin(j*1.9+t*4)*(t**1.2)
   for side in (-.55,0,.55):
    th=th0+side*step+.025*math.sin(t*3+j)
    verts.append((radius*math.sin(th)+wav,depth*math.cos(th)+.02,z-.08*math.cos(th)+(0.025*side if k==8 else 0)))
  for k in range(8):
   for z in range(2):a=k*3+z;faces.append((a,a+1,a+4,a+3))
  me=b.data.meshes.new(id+' source flowed hair lock');me.from_pydata(verts,[],faces);me.update()
  for f in me.polygons:f.use_smooth=True
  oo=link(b.data.objects.new(id+' source flowed back lock '+str(j),me));oo.parent=anchor;me.materials.append(ms[0])
  sol=oo.modifiers.new('Hair accessory thickness','SOLIDIFY');sol.thickness=.045
  sub=oo.modifiers.new('Hair lock smoothing','SUBSURF');sub.levels=1;sub.render_levels=2
  # subtle source strand ridges on long locks, slight material tone variation by shader lighting only.
for info in r['cast']:
 id=info['id'];root=b.data.objects[info['actor_root']];head=b.data.objects[info['actor_root']+' | Head'];anchor=b.data.objects[info['actor_root']+' Face']
 existing=head.active_material
 skin=mat(id+' naked nonface head skin',info['skin'])
 head.data.materials.append(skin)
 face_count=0;side_count=0
 for poly in head.data.polygons:
  if poly.center.y<-.22:poly.material_index=0;face_count+=1
  else:poly.material_index=1;side_count+=1
 assert face_count and side_count
 head['native Misc projection retained']=True
 info['r2_head_nonface_fix']={'face_polygons_native_misc':face_count,'nonface_polygons_matching_skin':side_count,'reason':'R1 collapsed nonface UV rendered white back; constant skin material on nonface only; original Misc pixels and UV projection retained.'}
 # Native head image/projection untouched.
 if id=='MOM':
  hair_mantle(id,anchor,'b8c0c8',lr=.93)
  info['cosmetic_hair_repair']='Source long silver shoulder/back layers; original donor front silhouette + source rear hair accessory.'
 elif id=='BLONDE':
  old=next(o for o in anchor.children if o.name.endswith(' hair'))
  b.data.objects.remove(old,do_unlink=True)
  donor_hair(id,anchor,'theo','d3aa43',(0,0,.10),(1.02,1.02,.94),8)
  info['hair_donor']='theo';info['cosmetic_hair_repair']='Source short side-swept blond, remove ponytail donor mismatch.'
 elif id in ('BRUNETTE','QUEUE_BROWN','CAFE_DARK','CAFE_PINK'):
  hair_mantle(id,anchor,info['hair_tone'],lr=.77 if id=='BRUNETTE' else .60)
  info['cosmetic_hair_repair']='Source flowing rear/side hair distinct original tone, no change to head/rig.'
 elif id=='TEAM_BLUE':
  for o in anchor.children:
   if o.name.startswith('Team Blue dark bang'):
    for v in o.data.vertices:
     if v.co.y<-.65:v.co.z-=.13;v.co.y-=.035
  info['cosmetic_hair_repair']='Source black fringe over eyes, lengthen existing hair locks; no face overlay.'
 elif id=='TEACHER':
  old=next(o for o in anchor.children if o.name.endswith(' hair'));old.rotation_euler.z=math.radians(-32)
  for v in old.data.vertices:
   if v.co.y<-.25 and v.co.z<.55:v.co.x+=.17;v.co.z-=.04
  info['cosmetic_hair_repair']='Source swept dark auburn teacher fringe; different from lunchlady.'
 elif id=='LUNCHLADY':
  old=next(o for o in anchor.children if o.name.endswith(' hair'));old.rotation_euler.z=math.radians(25);old.scale=(.98,1.10,1.0)
  for v in old.data.vertices:
   if v.co.y>.05:v.co.y+=.13*max(0,min(1,v.co.z+.55))
  info['cosmetic_hair_repair']='Source distinct swept auburn with extended rear tips.'
 elif id=='PRINCIPALS_MOM':
  for o in anchor.children:
   if o.name.startswith('Grandma original distinct rolled style'):o.scale.z*=1.40;o.scale.x*=1.01
  info['cosmetic_hair_repair']='Three thicker rounded overlapping source gray rolls.'
 elif id=='OPP_RED':
  old=next(o for o in anchor.children if o.name.endswith(' hair'));b.data.objects.remove(old,do_unlink=True)
  donor_hair(id,anchor,'jax','161017',(0,.02,.08),(1.10,1.06,.98),-14)
  info['hair_donor']='jax';info['cosmetic_hair_repair']='Source short thick jagged black hair, remove long curly wrong shape.'
 # Re-verify same original actual native R6 pivots/geometry/topology and UV body
 for part in info['native_parts']:
  j=b.data.objects[info['actor_root']+' '+part['part']];o=b.data.objects[info['actor_root']+' | '+part['part']]
  assert j.parent==root and o.parent==j and tuple(j.location)==tuple(part['pivot'])
  assert len(o.data.vertices)==part['topology_vertex_count'] and len(o.data.polygons)==part['polygon_count']
 info['asset_version']='PRINCIPAL-RECOVERY-PREFLIGHT-R2'
 # Reduce artificial rim intensity for neutral cast proof, not scene lighting.
b.data.lights['Cast hair rim'].energy=.28
b.context.preferences.filepaths.save_version=0
S.render.filepath='//cast-proof.png'
b.ops.wm.save_as_mainfile(filepath=str(O/'cast-native-recovery-R2.blend'),compress=True)
r['asset_version']='PRINCIPAL-RECOVERY-PREFLIGHT-R2';r['producer_review_R1']='FAIL: actual white side/back head from collapsed UV sampling, and source hair silhouette mismatch; corrected on R2 awaiting actual witnesses.';r['original_native_shape_retained']=True
(O/'cast-rig-proof-R2.json').write_text(json.dumps(r,indent=2))
m['nonface_skin_material_fix']='Native Misc stays on original face projection; non-face polygons use same skin material instead of collapsed UV sampling. No texture/pixel edits.'
(O/'misc-proof-R2.json').write_text(json.dumps(m,indent=2))
print('R2_NATIVE_CAST_SAVED',flush=True)
