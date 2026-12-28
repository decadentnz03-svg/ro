"""Golden gate, pas un rendu d'épisode. Aucun rig, aucune archive utilisateur, aucun frame vidéo."""
import math,sys,json,hashlib,os,argparse
from pathlib import Path
H=Path(__file__).resolve().parent;EP=H.parent;ROOT=EP.parent
sys.path[:0]=[str(H),str(EP),str(ROOT/'04_blender/scripts')]
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import scene_parts as st
from common import camera,ground,material
from build_full import render_settings
from animation import camera_path,mark_shots
from market import build_market
def setup(variant):
 bpy.ops.wm.read_factory_settings(use_empty=True);st.reset()
 if os.getenv('GOLDEN_MATERIAL_ROOT'):
  import reference_world;reference_world.AS=Path(os.environ['GOLDEN_MATERIAL_ROOT'])
 s=bpy.context.scene;render_settings(s,True);s.eevee.taa_render_samples=6
 s.render.use_overwrite=True;s.render.use_placeholder=False;assets=build_market()
 eye=(1.01,-3.03,1.60);target=(-.17,.46,1.25);cam=camera('CAM E03 / golden quầy hội',eye,target,29);cam.data.sensor_height=36;cam.data.sensor_fit='VERTICAL';cam.data.dof.use_dof=False;s.camera=cam
 camera_path(cam,[(1,eye,target),(24,(.95,-2.99,1.60),(-.15,.46,1.26))])
 mark_shots(s,{'fps':24,'frames':24,'shots':[{'shot':'Golden S18-b','camera':cam.name,'frame_in':1}]});s.frame_set(12)
 if variant in ('clay','base','light'):
  for m in bpy.data.materials:
   if not m.use_nodes:continue
   p=m.node_tree.nodes.get('Principled BSDF')
   if not p:continue
   for k,v in [('Metallic',0),('Roughness',.82),('Normal',None)]:
    if k not in p.inputs:continue
    for link in list(p.inputs[k].links):m.node_tree.links.remove(link)
    if v is not None:p.inputs[k].default_value=v
 if variant in ('clay','base'):
  for l in bpy.data.lights:
   if l.type=='SUN':l.energy=1.55
 if variant=='clay':
  s.view_layers[0].material_override=material('Diagnostic argile','#989a91',.87)
 if variant!='grade':
  s.view_settings.view_transform='AgX';s.view_settings.look='None';s.view_settings.exposure=0
 deps=bpy.context.evaluated_depsgraph_get();contacts={}
 for label,xy in [('cart',(-.70,.53)),('poteau',(-1.61,-.55)),('table',(.47-1.14/2+.06,-.28-.52/2+.055)),('table_avant',(1.17-.62/2+.06,-1.23-.53/2+.055))]:
  contacts[label]=ground(*xy,2.5,'Sàn')
 assert max(abs(x) for x in contacts.values())<.005,contacts
 uvs={}
 for k,v in assets['anchors'].items():
  uv=world_to_camera_view(s,cam,Vector(v));uvs[k]=[round(uv.x,4),round(uv.y,4),round(uv.z,3)]
 assert 0<uvs['tray'][0]<1 and .05<uvs['tray'][1]<.9 and uvs['tree'][2]>uvs['tray'][2]
 assert not any(o.type=='ARMATURE' for o in s.objects) and not cam.data.dof.use_dof
 assert not any(o.type=='FONT' and o.data.extrude!=0 for o in s.objects)
 out=dict(variant=variant,renderer=bpy.app.version_string,engine=s.render.engine,resolution=[270,480],samples=s.eevee.taa_render_samples,source_commit=os.getenv('GITHUB_SHA'),github_run=os.getenv('GITHUB_RUN_ID'),entry='roblox-system/episode03/golden/render.py → market.build_market, common.gltf/ground, reference_world.pbr/surface, build_full.render_settings, animation.camera_path/mark_shots',reference='STYLE-SPEC 1.0 / BAO-124 (private; no reference pixels in Git)',eye=[round(float(x),4) for x in cam.location],lens=29,vfov=round(math.degrees(2*math.atan(36/58)),3),dof=False,actor_count=0,contacts=contacts,anchors_uv_0bottom=uvs,scales_m={'cart_height':1.94,'service_counter':.90,'near_pickup_table':.72,'front_canopy_height':2.20},meshes_source=list(st.P),texture_hero_wood=1024,texture_hero_stone=1024,sky='clear physical-direction gradient, no clouds/no artificial noise',sun=3.25 if variant not in ('clay','base') else 1.55,gate='technical only; visual/ROI and approval required')
 out['local_material_changes']={m.name:{'metallic_before_g4':m['golden_g4_metallic_original'],'metallic_after':round(m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value,3)} for m in bpy.data.materials if 'golden_g4_metallic_original' in m}
 out['glass']={'alpha':.065,'specular_ior_level':.18,'roughness':.16,'emission':False};out['pavement']={'albedo_mix_neutral':.22,'normal_strength':.145};out['grade_unchanged_from']='G3'
 return s,out
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--variant',choices=['clay','base','light','material','grade'],default='grade');p.add_argument('--preflight',action='store_true');a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);s,q=setup(a.variant);o=Path(a.out);o.mkdir(exist_ok=True,parents=True)
 if not a.preflight:
  f=o/(a.variant+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);q['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
 (o/(a.variant+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2));print('GOLDEN_CHECK',json.dumps(q),flush=True)
if __name__=='__main__':main()
