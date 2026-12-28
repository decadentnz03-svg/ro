"""Inspect all 7 supplied .blend files, list collections and compatible FK bones. No autoexec."""
import bpy,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import ROOT
from rigs import FK
def main():
 paths=sorted((ROOT/'local/import/rigs').rglob('*.blend'))
 face_paths=sorted((ROOT/'local/import/faces').rglob('*.png'))
 if len(paths)!=7 or len(face_paths)!=377:raise ValueError('Không đủ 7 rig / 377 face.')
 rows=[]
 for path in paths:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  with bpy.data.libraries.load(str(path)) as (a,b):
   names=[n for n in a.collections if 'starter' in n.lower()]
   if not names:raise RuntimeError('Không thấy collection của '+path.name)
   b.collections=list(names)
  armatures=[]
  for c in b.collections:
   if not c:continue
   if c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
   for o in c.all_objects:
    if o is not None and o.type=='ARMATURE' and o not in armatures:armatures.append(o)
  row={'file':path.name,'collections':names,'armatures':[{'name':o.name,'bone_count':len(o.data.bones),'fk13_available':set(FK)<=set(o.pose.bones.keys()),'missing_fk':[x for x in FK if x not in o.pose.bones]} for o in armatures]}
  rows.append(row);print(path.name, row['armatures'],flush=True)
 catalog={'rigs':rows,'faces':[p.name for p in face_paths],'status':'inventory actual; production Blocky verified, other rigs only metadata/armature capability verification'}
 p=ROOT/'local/asset-catalog.json';p.write_text(json.dumps(catalog,ensure_ascii=False,indent=2));print('CATALOG',len(rows),len(face_paths))
if __name__=='__main__':main()
