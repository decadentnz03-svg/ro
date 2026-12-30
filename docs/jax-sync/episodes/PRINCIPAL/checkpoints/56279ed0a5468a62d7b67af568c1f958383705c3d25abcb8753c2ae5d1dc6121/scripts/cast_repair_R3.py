"""Final targeted source hair correction from R2 actual cast proof.
Native bodies/pivots/head image/UV unchanged; source Mom and long-haired extras use original
straight Theo donor with local cosmetic length adaptation; source wardrobe knit only."""
import bpy as b,json,math
from pathlib import Path
from mathutils import Vector as V
P=Path(__file__).resolve().parents[1];O=P/'preflight';S=b.context.scene
r=json.loads((O/'cast-rig-proof-R2.json').read_text());m=json.loads((O/'misc-proof-R2.json').read_text())
def col(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in a)
def newmat(name,h):
 a=b.data.materials.new(name);a.use_nodes=True;a.diffuse_color=(*col(h),1);p=a.node_tree.nodes['Principled BSDF'];p.inputs[0].default_value=a.diffuse_color;p.inputs['Roughness'].default_value=.72;p.inputs['Specular IOR Level'].default_value=.18;return a
def xyz(p):return V((p[0],p[2],p[1]))
k=json.loads((P/'repo/assets/cast/theo/avatar.json').read_text())['accessories'][0]
for info in r['cast']:
 id=info['id'];u=b.data.objects[info['actor_root']];anchor=b.data.objects[info['actor_root']+' Face'];head=b.data.objects[info['actor_root']+' | Head']
 if id in ('MOM','BRUNETTE','QUEUE_BROWN','CAFE_DARK','CAFE_PINK'):
  for o in list(anchor.children):
   if o.name.endswith(' hair') or 'source flowed back lock' in o.name:b.data.objects.remove(o,do_unlink=True)
  me=b.data.meshes.new(id+' source long straight original donor hair');me.from_pydata([xyz(p) for p in k['verts']],[],[tuple(reversed(f)) for f in k['faces']]);me.update()
  # Native source donor hair mesh only (not body rig). Extend lower existing same flowing locks toward upper torso.
  length={'MOM':.82,'BRUNETTE':.70,'QUEUE_BROWN':.48,'CAFE_DARK':.56,'CAFE_PINK':.54}[id]
  for vv in me.vertices:
   x,y,z=vv.co
   low=max(0.,min(1.,(.37-z)/1.09))
   side=max(0.,min(1.,(abs(x)-.24)/.25));rear=max(0.,min(1.,(y+.25)/.5))
   weight=max(side,rear)
   dz=length*low**1.35*weight*(.94+.06*math.sin((x+1)*5))
   vv.co.z-=dz
   if vv.co.z<-.67 and weight>.40:
    # hair follows outside neck/torso, no accidental torso embedding
    if y>0:vv.co.y=max(y,.52+.055*low)
    elif abs(x)>.28:vv.co.y=min(y,-.53-.05*low)
    vv.co.x*=1+.06*low
  me.update()
  for f in me.polygons:f.use_smooth=True
  uv=me.uv_layers.new(name='Original donor UV')
  for lp in me.loops:
   x,y=k['uvs'][lp.vertex_index];uv.data[lp.index].uv=(x,1-y)
  o=b.data.objects.new(info['actor_root']+' hair R3',me);S.collection.objects.link(o);o.parent=anchor;o.location=(0,.0,.07);o.scale=(1.04,1.07,1.00);me.materials.append(newmat(id+' source long hair tone',info['hair_tone']))
  info['hair_donor']='theo';info['cosmetic_hair_repair_R3']='Actual source long flowing straight silhouette; removed visible wrong tied bun/short blunt R2 mantle, lengthened exact native donor accessory locally. Original six body pieces, head/misc unchanged.'
 if id=='TEAM_BLUE':
  for o in list(anchor.children):
   if o.name.startswith('Team Blue dark bang'):
    vx=[v.co.x for v in o.data.vertices];cx=sum(vx)/len(vx)
    for v in o.data.vertices:
     v.co.x=cx+(v.co.x-cx)*1.40
     if v.co.y<-.65:v.co.z-=.06;v.co.y-=.015
  info['cosmetic_hair_repair_R3']='Source dark continuous fringe over eyes; broaden existing hair-only strands, retain native face texture.'
 if id=='MOM':
  for part in ['arm','torso']:
   ma=b.data.materials['mom '+part+' source wardrobe']
   for node in ma.node_tree.nodes:
    if node.type=='TEX_IMAGE':
     # replace only authored clothing texture with source knit detail, never Misc.
     n=node.image.name.split('.')[0]+'.png'
     if (O/'materials-R3'/n).is_file():
      im=b.data.images.load(str(O/'materials-R3'/n),check_existing=False);im.pack();node.image=im
  info['wardrobe_repair_R3']='Muted cyan sweater knit small source texture detail, same palette/collar/black ribbon and source outfit.'
 for p in info['native_parts']:
  j=b.data.objects[info['actor_root']+' '+p['part']];o=b.data.objects[info['actor_root']+' | '+p['part']]
  assert j.parent==u and o.parent==j and tuple(j.location)==tuple(p['pivot'])
  assert len(o.data.vertices)==p['topology_vertex_count'] and len(o.data.polygons)==p['polygon_count']
 assert head.active_material.node_tree.nodes['Native Misc'].image.packed_file
 info['asset_version']='PRINCIPAL-RECOVERY-PREFLIGHT-R3'
# Remove unused orphaned old hair meshes only from fresh preflight copy? Keep to preserve history native file prior copy; no link to visible.
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(O/'cast-native-recovery-R3.blend'),compress=True)
r['asset_version']='PRINCIPAL-RECOVERY-PREFLIGHT-R3';r['producer_review_R2']='Actual R2 corrected white nonface head, source hair bun/length mismatch still for Mother and long dark-haired girls, source fringe. R3 only source-accessories & wardrobe knit, native rig & Misc intact.'
(O/'cast-rig-proof-R3.json').write_text(json.dumps(r,indent=2));(O/'misc-proof-R3.json').write_text(json.dumps(m,indent=2))
print('R3_NATIVE_SAVED')
