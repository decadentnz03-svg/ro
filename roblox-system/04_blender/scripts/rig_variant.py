"""Browse/append supplied rig variants locally; 13-FK smoke animation, no redistribution."""
import argparse,json,sys,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT
from rigs import FK,pose
def append_variant(filename):
 p=next((ROOT/'local/import/rigs').rglob(filename),None)
 if p is None:raise FileNotFoundError(filename)
 with bpy.data.libraries.load(str(p)) as (a,b):
  names=[n for n in a.collections if 'starter' in n.lower()]
  if not names:raise RuntimeError('No Starter collection')
  b.collections=list(names)
 arm=None
 for c in b.collections:
  if c is None:continue
  bpy.context.scene.collection.children.link(c)
  for o in c.all_objects:
   if o and o.type=='ARMATURE':arm=o
 if arm is None:raise RuntimeError('No armature')
 if set(FK)-set(arm.pose.bones.keys()):raise RuntimeError('Not FK-13 compatible')
 for side in ('L','R'):
  for part in ('Arm','Leg'):
   control=arm.pose.bones.get(part+' Settings.'+side)
   if control and 'IK/FK Switch' in control:control['IK/FK Switch']=0
 return arm
def smoke(filename,save=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 arm=append_variant(filename);scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=48;scene.render.fps=24
 pose(arm,1,{});pose(arm,24,{'Upperarm.R':(20,0,-20),'Head':(3,8,0)});pose(arm,48,{})
 scene.frame_set(24);bpy.context.view_layer.update()
 curves=[f for f in arm.animation_data.action.fcurves if f.data_path.endswith('rotation_euler')]
 assert len(curves)==39,f'{filename} {len(curves)} FK curves'
 res={'rig':filename,'name':arm.name,'bones':len(arm.data.bones),'fk_curves':len(curves),'frame_check':24,'status':'FK key/skeleton smoke only; visual UV/head/clothing not tested'}
 if save:bpy.ops.wm.save_as_mainfile(filepath=str(save),compress=True)
 return res
def main():
 p=argparse.ArgumentParser();p.add_argument('--rig');p.add_argument('--all',action='store_true');p.add_argument('--label');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 if a.all:
  result=[smoke(x.name) for x in sorted((ROOT/'local/import/rigs').rglob('*.blend'))]
  (ROOT/'local/rig-smoke.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('SMOKE',json.dumps(result,ensure_ascii=False))
 else:
  if not a.rig or not a.label:p.error('Provide --rig filename --label unique.')
  save=ROOT/'04_blender'/('rig-'+a.label+'.blend')
  if save.exists():raise FileExistsError(save)
  print('SMOKE',json.dumps(smoke(a.rig,save),ensure_ascii=False))
if __name__=='__main__':main()
