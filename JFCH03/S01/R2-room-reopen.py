"""First exact stock C4 depth repair only. Reopen verified scene, preserve actors/cameras/props. No render."""
import bpy as b,hashlib,json
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parents[1];native=Path(b.data.filepath)
assert hashlib.sha256(native.read_bytes()).hexdigest()=='498201f5c75110e59a092d2c611ffd2b520ac89d07066f8d45d51ff53481ed4f'
s=b.context.scene;O=b.data.objects;room=b.data.collections['Architektur · Wohnzimmer']
vv=[(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
ff=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(n,p,dim,key,bev=.028):
 m=b.data.meshes.new(n);m.from_pydata([tuple(v[i]*dim[i]/2 for i in range(3))for v in vv],[],ff);m.update();o=b.data.objects.new(n,m);room.objects.link(o);o.location=p;o.data.materials.append(b.data.materials[key])
 if bev:
  a=o.modifiers.new('Weiche reale Kante','BEVEL');a.width=min(bev,min(dim)*.3);a.segments=2;o.modifiers.new('Flächennormale','WEIGHTED_NORMAL')
 return o
# Finished parquet top remains z=0 exactly. Underlayment top lowered from coplanar z0 to -0.05;
# prevents double surface/depth fighting, maintains actual authored foot/prop support.
base=O['Echtholz-Unterboden'];base.location.y=-6.6;base.location.z=-.165;base.scale.y=28.2/15
for j in range(1,18):
 y=-7.1-.775*j
 for i in range(5):
  x=-7.84+3.92*i
  box('Eiche · Vorderparkett %02d-%d'%(j,i),(x,y,-.025),(3.904,.763,.05),'Oak'+str(1+(-j+i*3)%4),.008)
# All current camera positions now physically within one complete living-room set. Same styling, no imported map.
for x in [-9.8,9.8]:
 side='links' if x<0 else 'rechts'
 box('Mintwand vorn '+side,(x,-13.45,4.25),(.25,14.5,8.5),'Mint')
 box('Mintwand obere Zone '+side,(x,-7.25,9.50),(.25,26.9,2.0),'Mint')
 xx=x+.19 if x<0 else x-.19
 box('Sockelleiste vorn '+side,(xx,-13.45,.24),(.12,14.5,.48),'Ivory')
 box('Deckenleiste '+side,(xx,-7.25,10.35),(.18,26.9,.20),'Ivory')
box('Mintwand oberhalb hinten',(0,6.2,9.50),(19.6,.28,2.0),'Mint')
box('Deckenleiste hinten',(0,6.02,10.35),(19.6,.24,.19),'Ivory')
# Actual overhead shell, above all current light fixtures, preserving bright original key/rim.
box('Wohnzimmer Deckenfläche',(0,-7.25,10.64),(19.6,26.9,.28),'Ivory',.018)
s['stage']='S01 R2 physical room depth and floor underlayer correction after actual GHA stock collector 53121907284; actor/camera/prop transforms unchanged; no stage lock'
s.frame_set(1);b.context.view_layer.update();b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'R2-room'/'native.blend'),compress=True)
print('R2 exact scene art reopening',len(s.objects),'objects',s.frame_end,'frames')
