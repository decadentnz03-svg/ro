"""Exact owner Misc20 face overlay on unchanged approved Dad head (A3 actual same topology panel).
Only source-visible lounge S01 n84..117. Full9 donor neutral panel hidden. No native render.
"""
import bpy as b,hashlib,json,sys,zipfile,tempfile,struct
from pathlib import Path
from mathutils import Matrix
p=Path(b.data.filepath).parent;N=Path(b.data.filepath);H=lambda x:hashlib.sha256(x).hexdigest()
mode,archive,manifest,panel_source=sys.argv[sys.argv.index('--')+1:];archive,manifest,panel_source=map(Path,(archive,manifest,panel_source));assert mode in ('scene','donor')
oldsha=H(N.read_bytes());assert oldsha==('2ff4c40b5724cb5d64bab119a2705473ac6dc2a1672769a33987798ea0b9f9d6'if mode=='scene'else '79baa7dadf6144854747d998d23161f3f038587441097b72562f7697c0bac793')
m=json.loads(manifest.read_text());assert H(archive.read_bytes())==m['archive_sha256']=='4d5f34b6c796979abba2c9a845d3f81625b630a953684bffee3249cf2a84a89f'
mems={x['member']:x['sha256']for x in m['members']};O=b.data.objects;s=b.context.scene;s.frame_set(1);b.context.view_layer.update()
# Restore exact previous EP04 R11 Redhead neutral selector from old R7 donor before Dad addition.
if mode=='donor':
 head=O['Redhead | Head'];mat=head.active_material;nt=mat.node_tree;base_node=nt.nodes.get('Image Texture');base=base_node.image;base_sha=H(base.packed_file.data);assert base_sha=='e41f18417d7cd67c4c33e277101c731bb227d056449675df957d6cc73e11be65';w,hh=base.size
 px=list(base.pixels);matte=tuple(px[:3]);mem=m['exact_member_prefix']+'texture.0135.png'
 with zipfile.ZipFile(archive)as z:raw=z.read(mem)
 assert H(raw)==mems[mem]=='d1cdc19369db65d7d6303b54f40b95542259d3c83fe20ee280e50b8e4615a1a7'
 with tempfile.TemporaryDirectory()as q:
  f=Path(q)/'exact-MISC0135.png';f.write_bytes(raw);im=b.data.images.load(str(f),check_existing=False);im.scale(w,hh);rgba=list(im.pixels);b.data.images.remove(im)
 out=[]
 for i in range(0,len(rgba),4):
  a=rgba[i+3];out.extend([rgba[i+j]*a+matte[j]*(1-a)for j in range(3)]+[1.])
 im=b.data.images.new('Redhead | genuine MISC0135 source state',w,hh,float_buffer=True,alpha=True);im.colorspace_settings.name=base.colorspace_settings.name;im.alpha_mode=base.alpha_mode;im.pixels.foreach_set(out);im.update();im.pack();im.filepath='//packed/Redhead-source-MISC0135.exr';im['owner_exact_member']=mem;im['owner_exact_png_sha256']=H(raw)
 tex=nt.nodes.new('ShaderNodeTexImage');tex.name='Redhead genuine MISC0135 source reaction';tex.image=im;tex.extension=base_node.extension;tex.interpolation=base_node.interpolation
 if base_node.inputs['Vector'].links:nt.links.new(base_node.inputs['Vector'].links[0].from_socket,tex.inputs['Vector'])
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.name='Redhead reversible source MISC0135 selector';mix.blend_type='MIX';nt.links.new(base_node.outputs['Color'],mix.inputs[1]);nt.links.new(tex.outputs['Color'],mix.inputs[2]);nt.links.new(mix.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color']);nt.nodes.active=base_node;mix.inputs[0].default_value=0
 assert H(im.packed_file.data)=='011ee5cda51627a63b89e0b50c0f1b34b22b1f56be4f1f53b8a2ac0d94601942'
# Identical Dad source head topology verified before importing existing panel only.
dadhead=O['R6 | Head'];headsha=H(b''.join(struct.pack('fff',*v.co)for v in dadhead.data.vertices));assert headsha=='ed98406d5d382e4aebc0b051c8dbbe60a115a6093c03c335eb5b4b0e6e17fece'
names={o.name for o in O};srcname='Dad · genuine Misc face surface 4-59';srcsha=H(panel_source.read_bytes())
with b.data.libraries.load(str(panel_source),link=False)as(src,dst):
 assert srcname in src.objects;dst.objects=[srcname]
panel=dst.objects[0];assert panel and len(panel.data.vertices)==169 and len(panel.data.polygons)==236 and panel.parent_type=='OBJECT'
panel.parent=dadhead;panel.matrix_parent_inverse=Matrix.Identity(4);panel.matrix_basis=Matrix.Identity(4)
for o in list(O):
 if o.name not in names and o!=panel:b.data.objects.remove(o,do_unlink=True)
panel.name='Dad · genuine Misc20 source face surface';panel.data.name='Dad · existing verified FacePanel same topology Misc20';panel.animation_data_clear();panel.color=(0,0,0,1)
assert panel.name not in s.objects;dadhead.users_collection[0].objects.link(panel);panel.hide_viewport=False;panel.hide_set(False);panel.update_tag();b.context.view_layer.update()
mat=panel.active_material;mat.name='DAD | exact genuine Misc20 overlay on unchanged Honey skin'
member=m['exact_member_prefix']+'texture.0020.png'
with zipfile.ZipFile(archive)as z:raw=z.read(member)
assert H(raw)==mems[member]=='0472210f829510499d1bcf33f1dd2483cb4205f8408fe1da1447cc5ae4cbf7d9'
with tempfile.TemporaryDirectory()as temp:
 f=Path(temp)/'Genuine exact MISC 0020 PNG.png';f.write_bytes(raw);im=b.data.images.load(str(f),check_existing=False);im.name='Genuine exact MISC 0020 PNG';im.pack();im.filepath='//packed/Genuine-exact-MISC0020.png'
assert H(im.packed_file.data)==H(raw);im['owner_exact_member']=member;im['owner_exact_png_sha256']=H(raw)
for name,newname in [('Exact genuine MISC 4','Exact genuine MISC 20 A'),('Exact genuine MISC 59','Exact genuine MISC 20 B')]:
 node=mat.node_tree.nodes[name];node.image=im;node.name=newname;node.label='Exact original owner MISC20'
# Native scene source frontal F168..234: n84..117. Old non-Misc sculpt groups stay hidden.
if mode=='scene':
 for n,hidden in [(1,True),(84,True),(85,False),(118,False),(119,True),(149,True)]:
  panel.hide_render=hidden;panel.keyframe_insert('hide_render',frame=n)
 for fc in panel.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='CONSTANT'
else:panel.hide_render=True
inv=json.loads((p/'inventory.json').read_text());parts=inv['actors']['DAD | R6']['parts'];parts.append({'object':panel.name,'part_id':panel.name,'material_roles':{'0':'face'}});parts.sort(key=lambda x:x['object']);(p/'inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2)+'\n')
# Drop imported unused 4/59 images/materials and parent-only data without changing original objects.
for im0 in list(b.data.images):
 if im0.name in ('Genuine exact MISC 0004 PNG','Genuine exact MISC 0059 PNG') and im0.users==0:b.data.images.remove(im0)
assert names<=set(x.name for x in O);assert H(b''.join(struct.pack('fff',*v.co)for v in dadhead.data.vertices))==headsha
rows=[]
for n in range(1,150)if mode=='scene'else [1]:
 s.frame_set(n);b.context.view_layer.update();deps=b.context.evaluated_depsgraph_get();actual=not panel.evaluated_get(deps).hide_render;assert actual==(mode=='scene'and 85<=n<=118)
 e=panel.evaluated_get(deps);head=dadhead.evaluated_get(deps);err=max(abs(e.matrix_world[i][j]-head.matrix_world[i][j])for i in range(4)for j in range(4));print('Panel transform check',mode,n,actual,err,'parent',panel.parent.name,'basis',list(panel.matrix_basis),'pw',list(e.matrix_world),'hw',list(head.matrix_world),flush=True) if err>1e-6 else None;assert err<1e-6
 rows.append({'native_frame':n,'output_ordinal':n-1,'source_ordinal':2*(n-1),'source_pts':512*(n-1),'panel_visible':actual,'genuine_Misc_ID':20 if actual else None})
(p/'R14-Dad20-panel-proof.json').write_text(json.dumps({'scope':'exact source-visible Dad face overlay only, original approved head/skin/rig geometry unchanged; old non-Misc sculpt remains hidden; no local render or new design','mode':mode,'prior_native_sha256':oldsha,'source_existing_panel_native_sha256':srcsha,'source_panel_name':srcname,'same_original_head_vertex_sha256':headsha,'panel_vertices':169,'panel_faces':236,'owner_archive_sha256':m['archive_sha256'],'exact_member':member,'raw_sha256':H(raw),'packed_sha256':H(im.packed_file.data),'actual_rows':rows},indent=2)+'\n')
b.context.preferences.filepaths.save_version=0;b.context.preferences.filepaths.file_preview_type='NONE';s.frame_set(1);b.ops.wm.save_as_mainfile(filepath=str(N),compress=True,relative_remap=False)
