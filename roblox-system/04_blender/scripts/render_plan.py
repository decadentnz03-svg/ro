"""Run actual resolved plan, save scene or QA stills (first/mid/end each shot)."""
import argparse,json,sys,math,bpy,time
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_full import build_full,render_settings
from reference_sample import build_reference_scene
from common import ROOT,OUT,camera_clear
from animation import apply_plan
from lighting import actor_lights
def actor_box(scene,cam,coll):
 pts=[]
 for o in coll.all_objects:
  if o is None or o.type!='MESH' or o.hide_render:continue
  for p in o.bound_box:pts.append(world_to_camera_view(scene,cam,o.matrix_world@Vector(p)))
 if not pts:return None
 lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
 w=max(0,hi[0]-lo[0]);h=max(0,hi[1]-lo[1]);vis=max(0,min(1,hi[0])-max(0,lo[0]))*max(0,min(1,hi[1])-max(0,lo[1]))
 return {'bbox':lo[:2]+hi[:2],'height_fraction':h,'in_frame_fraction':vis/(w*h) if w*h else 0.,'in_front':hi[2]>0}
def qa(s,marks,actors,plan):
 rows=[]
 for sh in plan['shots']:
  for f in sorted(set([sh['frame_in'],(sh['frame_in']+sh['frame_out'])//2,sh['frame_out']])):
   s.frame_set(f);bpy.context.view_layer.update();cam=s.camera;target=Vector(marks[sh['anchor']])+Vector((0,0,1.05));clear=camera_clear(cam,target,tuple(c.name for _,_,c in actors));boxes={arm.name:actor_box(s,cam,c) for arm,face,c in actors};main=boxes[actors[0][0].name];warnings=[]
   if not clear:warnings.append('Đường nhìn nhân vật bị chắn')
   if main is None or main['in_frame_fraction']<.95:warnings.append('Nhân vật chính bị cắt hoặc ẩn')
   if main is not None and not main['in_front']:warnings.append('Nhân vật sau camera')
   rows.append({'shot':sh['shot'],'frame':f,'camera':cam.name,'clear':clear,'people':boxes,'warnings':warnings})
 return rows
def main():
 p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--world',choices=['reference','legacy'],default='reference');p.add_argument('--grade',choices=['game','agx'],default='game');p.add_argument('--style',choices=['bright','natural','film'],required=True);p.add_argument('--hero',type=int,choices=[0,1,2],required=True);p.add_argument('--warm-grade',action='store_true');p.add_argument('--mode',choices=['check','stills','hook','preview','final'],default='check');p.add_argument('--label',required=True);p.add_argument('--only-frames',type=int,nargs='*',help='Only QA selected stills; numeric report always covers all six QA times.');a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 if a.mode=='final':raise RuntimeError('CINEMATIC_GATE_REQUIRED: legacy APPROVED.md does not authorize native production. Use 06_qa/cinematic/render_native.py with verified full-animatic receipt.')
 if not a.label.replace('-','').replace('_','').isalnum():raise ValueError('Tên phiên chỉ được chữ/số/gạch.')
 if a.world=='reference' and a.style!='bright':raise ValueError('Reference world uses --style bright by user reference; choose legacy for old look tests.')
 plan=json.loads(a.plan.read_text());s,marks,actors,cams=build_reference_scene(a.grade,a.hero) if a.world=='reference' else build_full(a.style,a.hero,'shot')
 apply_plan(s,plan,actors,marks);draft=a.mode!='final';render_settings(s,draft);s.render.fps=plan['fps'];
 if a.warm_grade:
  from final_grade import apply_grade
  apply_grade(s)
 rows=qa(s,marks,actors,plan)
 output=OUT/a.label
 if output.exists():raise ValueError('Phiên đã tồn tại; không overwrite.')
 output.mkdir(parents=True);(output/'qa.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));print('QA',json.dumps([{'shot':r['shot'],'frame':r['frame'],'warnings':r['warnings']} for r in rows],ensure_ascii=False),flush=True)
 s.frame_set(1);s.render.filepath='//'+a.label+'/f_'
 target=ROOT/'04_blender'/(a.label+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
 if a.mode=='check':return
 if a.mode=='stills':
  for r in rows:
   if a.only_frames and r['frame'] not in a.only_frames:continue
   s.frame_set(r['frame']);s.render.filepath=str(output/(r['shot']+'-%04d.png'%r['frame']));bpy.ops.render.render(write_still=True)
 elif a.mode=='hook':
  for sec in range(12):
   f=1+round(sec*.25*plan['fps']);
   if f>plan['frames']:break
   s.frame_set(f);s.render.filepath=str(output/('hook-%04d.png'%f));bpy.ops.render.render(write_still=True)
 elif a.mode in ('preview','final'):
  if any(r['warnings'] for r in rows):raise ValueError('Composition QA có lỗi; sửa staging trước render toàn bộ.')
  if a.mode=='final' and not (ROOT/'06_qa'/'APPROVED.md').is_file():raise RuntimeError('Chưa có user approval/QA ghi trong APPROVED.md.')
  s.render.filepath=str(output/'f_');bpy.ops.render.render(animation=True)
if __name__=='__main__':main()
