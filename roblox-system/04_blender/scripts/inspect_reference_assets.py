import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import gltf,bbox
bpy.ops.wm.read_factory_settings(use_empty=True)
for j,uid in enumerate(('548d4a0e62b54efcab4483fb6d0c3611','4038dd25616d420989b11c65a57fd35b','370ca970f4cd4c638f95fe17617d0bc1')):
 try:objs=gltf(uid,'Asset'+str(j))
 except FileNotFoundError:continue
 lo,hi=bbox(objs);print('BOUND',uid,tuple(lo),tuple(hi))
 for o in objs:
  print('MESH',o.name,tuple(round(x,2) for x in o.dimensions),[x.name for x in o.data.materials if x])
