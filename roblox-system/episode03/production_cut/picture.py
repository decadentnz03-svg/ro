"""Tập 3: production adapter của shot plan + environment golden đã kiểm; không dùng khung hình tĩnh thay hoạt hình."""
import os,sys,json,hashlib,argparse,math
from pathlib import Path
D=Path(__file__).resolve().parent;E=D.parent;ROOT=E.parent
sys.path[:0]=[str(D),str(E/'golden'),str(E),str(ROOT/'04_blender/scripts')]
import bpy
from palette import tint_instances
from mathutils import Vector
import render as golden, market, scene_parts as st, render_episode as movie
from animation import camera_path, mark_shots
from common import ground,material
from reference_world import surface,pbr
OLD_STATION=st.station
def leaflight():
 for ob in st.P['leaf_canopy'].objects:
  if ob.type!='MESH':continue
  for m in ob.data.materials:
   if m and m.use_nodes:
    n=m.node_tree.nodes.get('Principled BSDF')
    if n:
     n.inputs['Metallic'].default_value=0;n.inputs['Roughness'].default_value=.83;n.inputs['Specular IOR Level'].default_value=.26
def fixed_wood(n,x,y,z,w,d):
 st.block(n+' chân A',(.072,.26,z),(x-w*.36,y,z/2),'#665b50',.004)
 st.block(n+' chân B',(.072,.26,z),(x+w*.36,y,z/2),'#665b50',.004)
 st.block(n+' cạnh',(w,d,.043),(x,y,z-.018),'#9d7651',.004)
 surface(n+' mặt gỗ',(x,y,z+.006),w,d,pbr('wood_table',n+' gỗ CC0',tint=(.91,.84,.72,1)),.90,group='Décor')
def station(place,act):
 if place in ('fair','maze','kitchen','sweet'):
  before=set(bpy.context.scene.objects)
  market.build_market()
  # Đặt quầy ở dãy sau nhân vật. Không chặn trục thoát hoặc để tường mọc xuyên bàn.
  for ob in set(bpy.context.scene.objects)-before:
   if ob.parent or ob.type in ('LIGHT','CAMERA'):continue
   ob.location.x-=1.70;ob.location.y+=3.15
  # Quầy giữa giữ nguyên màu nhận diện G4; gian bên màu teal và gỗ, cụm vàng/kem chỉ ở vải bếp.
  if place in ('fair','sweet','kitchen'):
   st.real('tent',(4.43,5.75,0),2.70,17)
   st.real('stall',(-5.33,6.23,0),2.54,-24)
  if place=='maze':
   for x,y,w,d in [(-3.3,1.73,.18,2.1),(-3.99,2.7,1.53,.18),(2.7,3.37,.18,2.98),(3.51,4.8,1.8,.18),(.97,6.05,1.32,.18)]:
    st.block('Mê cung phấn', (w,d,1.96),(x,y,.98),'#dfe4df',.024)
  if place=='kitchen':
   fixed_wood('Bàn bếp hông quầy',-.6,3.2,.85,1.15,.55)
   pot=market.bowl('Chảo trên bàn ăn',(-.60,3.2,.86),.29,material('Chảo bếp kim loại','#58635c',.38))
   for i in range(4):st.ico('Bánh bếp',(-.72+(i%2)*.14,3.16+i//2*.12,.92),(.075,.075,.022),'#d1984e')
  if place in ('fair','maze'):
   st.fascia('LỄ HỘI MÙA HÈ',3.4,5.6,2.72,2.65,'#694632',.38)
   for x in (2.18,4.62):st.block('Trụ bảng hội',(.072,.09,2.72),(x,5.63,1.36),'#796453',.006)
 else:
  # G4 dùng chung vật liệu/thế giới; giữ cửa hàng, sân, vườn đúng diễn biến, không bê nguyên quầy vào lớp.
  st.sunsky=market.world;OLD_STATION(place,act)
  for x,y,z,rot in [(-3.29,8.61,5.6,46),(4.10,10.31,6.32,137),(-6.7,14.7,7.35,-49),(1.21,18.22,8.27,96)]:
   st.real('leaf_canopy',(x,y,0),z,rot)
  leaflight()
  if place in ('school','class'):
   fixed_wood('Ghế nghỉ trước hàng cây',1.9,3.15,.47,2.05,.46)
   if place=='class':
    # Chỗ ngồi của Tùng: mặt bàn gỗ là lớp giữa, hành lang và cửa sổ lớp đằng sau.
    fixed_wood('Bàn học Tùng',1.4,1.69,.71,1.18,.61)
    for x in [-3.3,-1.3,.7,2.7]:
     st.block('Mảng tường hành lang',(1.99,.23,3.15),(x,5.95,1.57),'#e1ccad',.008)
     st.block('Khung cửa lớp',(1.63,.08,1.19),(x,5.80,1.79),'#626b66',.006)
     for dx in (-.39,.39):st.block('Ô kính lớp',(.74,.035,1.03),(x+dx,5.747,1.79),'#78968f',.003)
  if place in ('shop','road'):
   fixed_wood('Kệ bày phấn đầu phố',.6,2.20,.82,1.05,.46)
   for j in range(3):
    st.block('Hộp phấn gỗ',(.25,.21,.052),(.28+j*.30,2.17,.86),'#b99266',.007)
    for k in range(4):st.block('Phấn trên kệ',(.039,.156,.030),(.195+j*.30+k*.05,2.17,.901),'#f3eddb' if j!=2 else '#829095',.004)
  if place=='garden':
   for x in (-2.10,.9):
    for z in (.29,.62):st.block('Thanh rào vườn',(2.04,.067,.078),(x,2.56,z),'#ad8e6c',.006)
  if place=='flower':
   fixed_wood('Bàn hoa',1.34,1.76,.77,1.21,.50)
   for j in range(3):
    x=.94+.37*j;st.block('Chậu hoa',(.17,.14,.23),(x,1.7,.89),'#ae7958',.016)
    for k in range(3):
     st.line('Cành bày',[(x,1.7,.98),(x+(k-1)*.072,1.7,1.32-.053*(k%2))],.009,'#526e43')
     st.ico('Bông bày',(x+(k-1)*.072,1.7,1.32-.053*(k%2)),(.067,.054,.058),['#eeb050','#cb685e','#e9c583'][k])
 tint_instances(st);bpy.context.view_layer.update()
def setup(i,draft):
 row=movie.PLAN['shots'][i-1];a,b=row['frame_in'],row['frame_out']
 if i==18:
  scene,q=golden.setup('grade');cam=scene.camera;cam.name=row['camera'];cam.animation_data_clear()
  eye=Vector((.982,-3.0113,1.60));target=Vector((-.163, .46,1.255))
  camera_path(cam,[(a,eye+Vector((-.20,-.035,0)),target+Vector((-.05,0,0))),(b,eye+Vector((.20,.035,0)),target+Vector((.05,0,0)))])
  scene.frame_start=a;scene.frame_end=b;mark_shots(scene,dict(fps=24,frames=movie.PLAN['frames'],shots=[row]));q.update(shot=row['shot'],place=row['place'],frames=[a,b],action=row['act'],environment_establishing_shot=True,source_assets=[st.UID[k] for k in st.P]);scene.frame_set(a)
 else:
  movie.station=station;scene,row,q=movie.buildshot(i,draft)
 # Tắt ray-tracing/motion blur như golden EEVEE, không tắt bóng thực; 1080 gốc không upscale.
 scene.render.resolution_x=1080;scene.render.resolution_y=1920;scene.render.resolution_percentage=25 if draft else 100;scene.render.fps=24
 scene.eevee.taa_render_samples=6 if draft else 8;scene.eevee.use_raytracing=False
 scene.render.use_motion_blur=False;scene.render.use_persistent_data=True;scene.render.use_placeholder=False;scene.render.use_overwrite=True
 q.update(golden_source='1eecd3a4f14d17876fe6d19a3c130140953eeca2',world_recipe='G4 / market.world',look=scene.view_settings.look,environment='G4 market.build_market' if row['place'] in ('fair','kitchen','sweet','maze') else 'Original place + G4 materials, world, dense canopy, dressed focal prop',source=os.getenv('GITHUB_SHA'),run=os.getenv('GITHUB_RUN_ID'))
 return scene,row,q
def main():
 p=argparse.ArgumentParser();p.add_argument('--shots',required=True);p.add_argument('--mode',choices=['preflight','boards','production','benchmark'],required=True);p.add_argument('--out',required=True);p.add_argument('--lo',type=int);p.add_argument('--hi',type=int);x=p.parse_args(sys.argv[sys.argv.index('--')+1:]);d=Path(x.out);d.mkdir(parents=True,exist_ok=True)
 for i in map(int,x.shots.split(',')):
  s,row,q=setup(i,x.mode in ('preflight','boards'));a,b=row['frame_in'],row['frame_out'];name=row['shot'];pref=d/name;pref.mkdir(exist_ok=True)
  if x.mode!='preflight':
   if x.mode=='boards':
    frames=[a,(a+b)//2,b]
    for f in frames:s.frame_set(f);s.render.filepath=str(pref/f'{f:06}.png');bpy.ops.render.render(write_still=True)
   else:
    lo,hi=(x.lo or a,x.hi or b) if x.mode=='production' else (a,a+1)
    assert a<=lo<=hi<=b;s.frame_start=lo;s.frame_end=hi;frames=list(range(lo,hi+1));s.render.filepath=str(pref/'p_');bpy.ops.render.render(animation=True)
   files=sorted(pref.glob('*.png'));assert len(files)==len(frames);q['hashes']={str(f):hashlib.sha256(p.read_bytes()).hexdigest() for f,p in zip(frames,files)};q['rendered']=frames
   # Nếu camera chuyển mà pixel bị đóng băng thì dừng (đừng xuất slideshow).
   assert len(set(q['hashes'].values()))>=min(2,len(frames))
  (d/f'{name}-{x.lo or a:05}-qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print('EP03_G4',x.mode,name,a,b,flush=True)
if __name__=='__main__':main()
