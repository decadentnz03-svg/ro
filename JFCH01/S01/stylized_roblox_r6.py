"""Owner-directed stylized Roblox 3D look revision. Exact native role identity untouched; no render."""
import bpy,sys,json,hashlib
from pathlib import Path
s=bpy.context.scene;p=Path(sys.argv[sys.argv.index('--')+1]);O=bpy.data.objects
src=Path(bpy.data.filepath);assert hashlib.sha256(src.read_bytes()).hexdigest()=='16b2db606443ccccd10b59ae942f642322a22152d4d1c87ec079b654c8fd4c57'
I=json.loads((p/'inventory.json').read_text());actor_names={q['object'] for a in I['actors'].values() for q in a['parts']};actor_mats={slot.material for n in actor_names for slot in O[n].material_slots if slot.material}
art_mats={slot.material for n in I['art'] for slot in O[n].material_slots if slot.material}
assert not (actor_mats & art_mats)
# Output optical style: true native R6 geometry, clean Standard saturation, broad direct diffuse,
# no filmic washed color or dramatic specular shine, no actor material/skin/face edits.
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=-.27;s.view_settings.gamma=1.0
if hasattr(s.eevee,'use_raytracing'):s.eevee.use_raytracing=False
for c in [O[n] for n in I['cameras']]:
 c.data.dof.use_dof=False
# Art-only very simple clean material palette. No actual actor texture replacement.
changes=[]
palette={
'amber oak':(.43,.19,.048),'heartwood':(.31,.112,.024),'ivory wall':(.86,.75,.53),'warm painted moulding':(.91,.87,.70),
'fir green':(.022,.24,.092),'cranberry':(.60,.025,.038),'aged brass':(.80,.42,.055),'blue wool':(.025,.088,.32),
'pine rug':(.025,.28,.115),'dry snow':(.90,.95,1.),'house in sage':(.11,.38,.39),'winter sky':(.27,.62,.88),
'ribbon ochre':(.85,.40,.045),'lacquer':(.029,.049,.065),'room ceiling / warm porcelain':(.87,.81,.66),
'crown / mellow cream':(.94,.84,.64),'tree trunk / dark walnut':(.17,.055,.014),'Christmas tree base / burgundy felt':(.42,.027,.037),
'winter roof / charcoal shingles':(.028,.052,.092),'porch wood / dark oak':(.29,.103,.025),'return siding / desaturated teal':(.105,.33,.34)
}
for m in sorted(art_mats,key=lambda x:x.name):
 if not m.use_nodes:continue
 n=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if n is None:continue
 if m.name in palette and not n.inputs['Base Color'].is_linked:
  color=(*palette[m.name],1);n.inputs['Base Color'].default_value=color;m.diffuse_color=color
 if not n.inputs['Metallic'].is_linked:n.inputs['Metallic'].default_value=0.
 if not n.inputs['Roughness'].is_linked:n.inputs['Roughness'].default_value=.76
 if not n.inputs['Specular IOR Level'].is_linked:n.inputs['Specular IOR Level'].default_value=.12
 changes.append(m.name)
# New original native holiday wrap motif; same rigid geometry and previous exact transfer identity.
m=bpy.data.materials['cranberry'];nodes=m.node_tree.nodes;links=m.node_tree.links;bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
tex=nodes.new('ShaderNodeTexCoord');noise=nodes.new('ShaderNodeTexVoronoi');noise.feature='F1';noise.voronoi_dimensions='3D';noise.inputs['Scale'].default_value=3.6;noise.inputs['Randomness'].default_value=.48
less=nodes.new('ShaderNodeMath');less.operation='LESS_THAN';less.inputs[1].default_value=.35
mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.inputs[1].default_value=(.60,.025,.038,1);mix.inputs[2].default_value=(.035,.27,.09,1)
links.new(tex.outputs['Generated'],noise.inputs['Vector']);links.new(noise.outputs['Distance'],less.inputs[0]);links.new(less.outputs[0],mix.inputs[0]);links.new(mix.outputs[0],bs.inputs['Base Color'])
# Camera-visible sky separate from gentle ambient fill. Real native geometry/lighting only.
w=s.world.node_tree;w.nodes.clear();out=w.nodes.new('ShaderNodeOutputWorld');fill=w.nodes.new('ShaderNodeBackground');sky=w.nodes.new('ShaderNodeBackground')
fill.inputs['Color'].default_value=(.45,.54,.67,1);fill.inputs['Strength'].default_value=.20
sky.inputs['Color'].default_value=(.035,.31,.61,1);sky.inputs['Strength'].default_value=1.00
lp=w.nodes.new('ShaderNodeLightPath');mix=w.nodes.new('ShaderNodeMixShader')
w.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);w.links.new(fill.outputs[0],mix.inputs[1]);w.links.new(sky.outputs[0],mix.inputs[2]);w.links.new(mix.outputs[0],out.inputs['Surface'])
light=[]
for name,power,color in [('window key',930,(1.,.94,.84)),('cool fill',590,(.88,.95,1.)),('ceiling bounce',440,(1.,.94,.83)),('window key.001',1300,(1.,.95,.85)),('cool fill.001',650,(.82,.93,1.)),('ceiling bounce.001',720,(.91,.96,1.))]:
 o=O[name];o.data.energy=power;o.data.animation_data_clear()
 if hasattr(o.data,'specular_factor'):o.data.specular_factor=.12
 if hasattr(o.data,'diffuse_factor'):o.data.diffuse_factor=1.0
 for f in (1,234,235,271):
  o.data.color=color
  o.data.keyframe_insert('color',frame=f)
 for fc in o.data.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
 light.append({'name':name,'energy':power,'color':color,'specular_factor':getattr(o.data,'specular_factor',None)})
# Real native historical compositor remains as source-motivated cue.
s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
out=p/'JFCH01_S01_R6_candidate.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
(p/'R6-stylized-look-delta.json').write_text(json.dumps({'previous_native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'current_native_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'style_direction':'Owner explicitly rejects realistic look; actual stylized Roblox R6 3D, Standard color, saturated flat clean art palette, original simplified festive wrap, broad diffuse low specular lighting. Camera and geometry unchanged.','actor_materials_not_modified':sorted(x.name for x in actor_mats),'art_only_materials_modified':changes,'actor_art_materials_disjoint':True,'light_setup':light,'source_historical_cue':'Existing R5 source-timed native sepia compositor unchanged.','visual_acceptance':'NOT ACCEPTED. Actual new character-focused GitHub renders + original left / render right producer review and independent QA required. Protected face/wardrobe remain exact; source mismatches explicitly show for owner decision, never silent identity replacement.'},ensure_ascii=False,indent=2)+'\n')
