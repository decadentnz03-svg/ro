"""Actual environment-only Blender proof + evaluated camera geometry, shared world_gate."""
import bpy,sys,argparse,math,json,hashlib,os,statistics
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import benmai_scene as w
from common import camera, ground,bbox
from animation import camera_path,mark_shots
from gate import digest,write
from capture import world_layout
FRAMES=336
def options():
 a=argparse.ArgumentParser();a.add_argument('--mode',choices=['preflight','panoramas','hero','motion'],required=True);a.add_argument('--out',required=True);a.add_argument('--lo',type=int,default=1);a.add_argument('--hi',type=int,default=FRAMES);a.add_argument('--only',default='');return a.parse_args(sys.argv[sys.argv.index('--')+1:])
def surf_z(x,y):
 try:z=ground(x,y,80,w.SURF)
 except ValueError:z=w.elev(x,y)
 if abs(x)<21.90 and abs(y)<3.25:z=max(z,w.DECK)
 return z
def eye(x,y,offset=2.45):return [x,y,surf_z(x,y)+offset]
def cam(name,eye,target,fov):
 c=camera(name,eye,target,36/(2*math.tan(math.radians(fov/2))));c.data.sensor_fit='VERTICAL';c.data.sensor_height=36;c.data.clip_end=1800;c.data.dof.use_dof=False;return c
def panos():
 qx=w.ZONES['quay'][0]
 arr=[
 ('P01','market',1,eye(-48,3.0,2.55),[-26,5.6,7.05],66,'Street player-scale: shop fronts, real asphalt, foreground kerb and tree, hills beyond'),
 ('P02','bridge_gate',84,eye(-18.0,-.4,2.55),[9,13,3.2],70,'On bridge: stone balustrade and river/hills on one side'),
 ('P03','quay',140,eye(qx-1.0,23.0,2.25),[-7.9,16,1.0],70,'Walkable lower bank: three arches, water and planted sloping river banks'),
 ('P04','east_bank',195,eye(23.1,-3.1,2.65),[-14,-1.0,5.4],67,'Back towards town across bridge; buildings and forested hills; no missing backside'),
 ('P05','hill_park',250,eye(58.1,26.8,2.55),[68,48,8.1],63,'Village road/park, varied wood roofs, trees, ridge behind'),
 ('P06','forest_edge',310,eye(55,-40,2.6),[51,-65,7.5],65,'Woodland trail, midground foliage, background forested mountains; physical route outside city')
 ]
 return [dict(id=k,zone=z,frame=f,eye=e,target=t,fov=v,why=why) for k,z,f,e,t,v,why in arr]
def manifest(s,ps):
 links=[('market','bridge_gate','West approach road'),('bridge_gate','east_bank','Stone bridge · actual CC BY 3 arches'),('bridge_gate','quay','Quay Walk'),('east_bank','hill_park','Hill Park Path'),('east_bank','forest_edge','Forest Trail'),('east_bank','forest_edge','East Riverside Footpath')]
 precedents=[
 {'id':'harpers-ferry-map','title':'Harpers Ferry NPS Lower Town topographic trail map','url':'https://home.nps.gov/hafe/planyourvisit/upload/Visitor-Center-to-Lower-Town-trail-map.pdf','observed_on':'2026-12-29','kind':'map','decisions':[
  {'id':'real-valley','observation':'Road and paths follow river terrace and topographic slopes rather than flat blank backdrop.','design':'Continuous sculpted riverbed and layered forest ridge, central three-arch stone bridge placed at real road height.','objects':['Valley terrain · one continuous heightfield','Surrounding mountain terrain · far horizon','Connected meandering river','Stone bridge · actual CC BY 3 arches'],'zones':['bridge_gate','quay','east_bank'],'connections':[{'from':'bridge_gate','to':'east_bank'}]},
  {'id':'real-routes','observation':'Slope paths connect settlement, bridge and wooded trails as legible geography.','design':'Separate climb to hill park and winding path into lower forest with persistent terrain anchors.','objects':['Hill Park Path','Forest Trail'],'zones':['east_bank','hill_park','forest_edge'],'connections':[{'from':'east_bank','to':'hill_park'},{'from':'east_bank','to':'forest_edge'}]}]},
 {'id':'bend-old-mill','title':'Deschutes River Trail Old Mill Reach official park map','url':'https://www.bendparksandrec.org/wp-content/uploads/2021/12/Old_Mill_Reach.pdf','observed_on':'2026-12-29','kind':'map','decisions':[
  {'id':'riverwalk-both-banks','observation':'Green river edge with distinct pedestrian route, continuous links and crossing.','design':'Quay Walk and East Riverside Footpath connect across real bridge, plus sidewalks separated from vehicle carriageway.','objects':['Quay Walk','East Riverside Footpath','West sidewalk 1','East sidewalk 1','Quay overlook terrace'],'zones':['bridge_gate','quay','east_bank','forest_edge'],'connections':[{'from':'bridge_gate','to':'quay'},{'from':'east_bank','to':'forest_edge'}]},
  {'id':'waterfront-pocket','observation':'River park routes have small amenities and defined water access rather than naked bank.','design':'Terrace with stone steps and little supported landing for river access, material and planting distinct from asphalt.','objects':['Quay overlook terrace','Quay terrace retaining','Small landing by water','Quay stone step 0','Quay Walk'],'zones':['quay'],'connections':[]} ]},
 {'id':'brattleboro-nrhp','title':'Brattleboro Downtown Historic District National Register description and footprint map','url':'https://npgallery.nps.gov/NRHP/GetAsset/NRHP/83003225_text','observed_on':'2026-12-29','kind':'architecture','decisions':[
  {'id':'market-frontage','observation':'Irregular differing-width commercial parcels on a terrace street, side lanes and a wooded ridge across river.','design':'Distinct Midcity modular facade layouts, varying roof heights/setbacks/local textures, side lane/upper walkway, no A overlaps.','objects':['Nhà phố • 01','Nhà phố • 02','Nhà phố • 03','Nhà phố • 04','Commercial side lane','Commercial upper walkway','West approach road'],'zones':['market','bridge_gate'],'connections':[{'from':'market','to':'bridge_gate'}]},
  {'id':'hill-footings','observation':'Buildings follow varying grade; lower structures and foundations rise on slopes toward residences.','design':'Wood-clad homes clustered on hill and foundations measured against actual plot terrain instead of floating/intersecting river.','objects':['Nhà đồi • 01','Nhà đồi • 03','Nhà đồi • 10','Nhà đồi • 12','Hill Park Path'],'zones':['east_bank','hill_park'],'connections':[{'from':'east_bank','to':'hill_park'}]}]}]
 return {'schema':'world-environment-v1','id':w.PID,'avatar_height_units':w.HERO,'fps':24,'frames':FRAMES,'places':[{'id':w.PID,'family':'valley settlement','layout':list(w.LAY.values()),
    'zones':[{'id':k,'purpose':p,'anchor_object':'Zone '+k} for k,p in [('market','market street'),('bridge_gate','bridge western approach'),('quay','waterfront footpath'),('east_bank','bridge eastern approach'),('hill_park','residential hill park'),('forest_edge','forest trail entrance')]],
    'ground_objects':[k for k,o in w.GEOM.items() if o.data and o.type=='MESH' and o.get('world_role') in ('terrain','horizon','path','bridge')],
    'environment':{'kind':'outdoor','biome':'temperate river valley / leafy forest','terrain_reason':'A complete curved river valley, foothills make geography coherent and horizon deep. Real walkable bridge crossing, west streets and east woodland village.','required_features':['terrain','horizon','vegetation','path','water','bridge','building'], 'connections':[{'from':a,'to':b,'object':o} for a,b,o in links],'precedents':precedents,'panoramas':ps}}]}
def actual_layout(s,m):
 bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get()
 return {w.PID:world_layout(m['places'][0],deps)}
def actual_context(s,c):
 # Actual raycast visibility: evaluate regular camera film samples, not merely declared model counts.
 # Each hit is evidence for visible role and its camera-plane coverage, depth. Tiny things may be undercounted.
 dep=bpy.context.evaluated_depsgraph_get();vf=c.data.view_frame(scene=s);xmin=min(x.x for x in vf);xmax=max(x.x for x in vf);ymin=min(x.y for x in vf);ymax=max(x.y for x in vf);z=vf[0].z
 nx,ny=32,56;hits={};rot=c.matrix_world.to_3x3();org=c.matrix_world.translation
 for j in range(ny):
  v=(j+.5)/ny
  for i in range(nx):
   u=(i+.5)/nx;dr=(rot@Vector((xmin+(xmax-xmin)*u,ymin+(ymax-ymin)*v,z))).normalized()
   h,loc,no,idx,ob,mat=s.ray_cast(dep,org,dr,distance=1800)
   if h and ob.name in w.GEOM:hits.setdefault(ob.name,[]).append((i,j,(loc-org).length/(w.HERO/5)))
 rows=[]
 for name,o in w.GEOM.items():
  got=hits.get(name);role=w.LAY[name]['role']
  if got:
   xx=[x[0] for x in got];yy=[x[1] for x in got];bb=[min(xx)/nx,min(yy)/ny,(max(xx)+1)/nx,(max(yy)+1)/ny];dep=float(statistics.median(x[2] for x in got))
  else:bb=None;dep=0.0
  rows.append(dict(object=name,role=role,visible=bool(got),depth_studs=dep,bbox=bb))
 return rows
def camera_audit(s,c):
 dep=bpy.context.evaluated_depsgraph_get();org=c.matrix_world.translation;forward=(c.matrix_world.to_3x3()@Vector((0,0,-1))).normalized()
 b,loc,_,_,ob,_=s.ray_cast(dep,org,forward,distance=1800)
 h=org.z-surf_z(org.x,org.y)
 collision=(b and (org-loc).length<.3) or h<1.3
 return dict(pos=list(org),forward=list(forward),fov=math.degrees(2*math.atan(18/c.data.lens))),bool(collision),h
def motion(s):
 # One continuous street-to-bridge route; cut once to side profile showing what the crossing spans.
 poses=[(1,eye(-48,3.0,2.55),[-32,5.5,6.7]),(50,eye(-43,3.2,2.55),[-27,7,6.5]),
        (107,eye(-37,3.35,2.58),[-23,3,5.7]),(169,eye(-30,3.05,2.58),[-8,-1,5.3]),
        (224,eye(-24,2.65,2.58),[5,-7,2.9]),(264,eye(-19.1,2.0,2.58),[9,-12,2.1])]
 a=cam('CAM_route_west_bridge',poses[0][1],poses[0][2],67)
 camera_path(a,poses)
 qx=w.ZONES['quay'][0]
 b=cam('CAM_quay_reveal',eye(qx-1.0,22.2,2.24),[3,-2.2,4.8],64)
 camera_path(b,[(265,eye(qx-1.0,22.2,2.24),[3,-2.2,4.8]),(336,eye(qx-.9,24.4,2.25),[3.8,-2.4,4.25])])
 mark_shots(s,{'fps':24,'frames':FRAMES,'shots':[{'shot':'Route market to bridge','camera':a.name,'frame_in':1},{'shot':'Reveal arch crossing from bank','camera':b.name,'frame_in':265}]})
 # Audit actual camera movement on every frame for continuity/collision, not just endpoints.
 rows=[];previous=None
 for f in range(1,FRAMES+1):
  s.frame_set(f);c=s.camera;v,collision,height=camera_audit(s,c);step=0 if previous is None or f==265 else (Vector(v['pos'])-Vector(previous)).length
  rows.append({'frame':f,'route':c.name,'pos':v['pos'],'forward':v['forward'],'eyes_above_ground':height,'collision':collision,'step_m':step});previous=v['pos']
 return rows
def main():
 a=options();d=Path(a.out);d.mkdir(parents=True,exist_ok=True)
 s=w.build();ps=panos();m=manifest(s,ps);write(d/'world-plan.json',m);layout=actual_layout(s,m)
 print('WORLD_SETUP',len(w.GEOM),'meshes',len(m['places'][0]['zones']),'zones',flush=True)
 # Pano proof uses planned exact cameras with independent raycast context per angle.
 rows=[]
 for p in ps:
  c=cam('CAM_'+p['id'],p['eye'],p['target'],p['fov']);s.camera=c;s.frame_set(p['frame']);bpy.context.view_layer.update()
  v,collision,height=camera_audit(s,c);ctx=actual_context(s,c)
  q=dict(id=p['id'],place=w.PID,zone=p['zone'],frame=p['frame'],actor_count=0,scene_token=w.TOKEN,camera_collision=collision,camera=v,context=ctx,eyes_above_ground=height)
  if a.mode in ('panoramas','hero') and (not a.only or p['id'] in a.only.split(',')):
   folder=d/('panoramas' if a.mode=='panoramas' else 'hero');folder.mkdir(exist_ok=True)
   s.render.resolution_percentage=25 if a.mode=='panoramas' else 100;s.eevee.taa_render_samples=8 if a.mode=='panoramas' else 12
   img=folder/(p['id']+'.png');s.render.filepath=str(img);bpy.ops.render.render(write_still=True);q.update(image=str(img.relative_to(d)),sha256=hashlib.sha256(img.read_bytes()).hexdigest())
  rows.append(q)
  from world_gate import context_summary
  print('PANO_QA',p['id'],collision,round(height,3),context_summary(ctx),flush=True)
 write(d/'world-actual.json',dict(producer='blender-environment-v1',manifest_digest=digest(m),layouts=layout,panoramas=rows))
 route=motion(s);write(d/'route-actual.json',{'frames':FRAMES,'source':os.environ.get('GITHUB_SHA'),'scene_token':w.TOKEN,'cuts':[265],'samples':route})
 print('ROUTE_QA',max(x['step_m'] for x in route),min(x['eyes_above_ground'] for x in route),sum(x['collision'] for x in route),flush=True)
 if any(x['collision'] for x in route):raise ValueError('camera collision or too low')
 if a.mode=='motion':
  s.render.resolution_percentage=25;s.eevee.taa_render_samples=2;s.frame_start=a.lo;s.frame_end=a.hi;folder=d/'frames';folder.mkdir(exist_ok=True);s.render.filepath=str(folder/'p_');bpy.ops.render.render(animation=True)
  files=sorted(folder.glob('p_*.png'));assert len(files)==a.hi-a.lo+1
  hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files};write(d/'motion-receipt.json',dict(run=os.environ.get('GITHUB_RUN_ID'),source=os.environ.get('GITHUB_SHA'),scene_token=w.TOKEN,lo=a.lo,hi=a.hi,hashes=hashes))
if __name__=='__main__':main()
