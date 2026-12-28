"""Rig công khai tự tạo: skeleton FK tương thích driver 13 xương hệ gốc; +Y là mặt."""
import bpy,math
from mathutils import Vector,Matrix
from common import collection,ground
from rigs import FK,pose,attach_prop
from scene_parts import block,line,ico,mat,R
PALETTE={'LINH':('#32798d','#253e60','#69442f','#edb78d'),'TÙNG':('#9a4544','#253d51','#473526','#e6ac83'),'MI':('#efb44c','#625fa2','#5c382b','#edb285'),'BA':('#db822e','#2f4958','#393334','#bf896c'),'CHÚ':('#3e6c87','#293c54','#43362a','#d59b78'),'BÁC':('#548d69','#314c47','#887061','#c99272'),'CÔ':('#8162a1','#3c4968','#4e342a','#dba686'),'MẸ':('#c6746b','#4c6170','#70472e','#e3ab87')}
def build(name,pos=(0,0),height=1,heading=180,mood='neutral',tool=None):
 shirt,pants,hair,skin=PALETTE[name];dark='#292c35';cl=collection('Cast '+name+' '+str(pos))
 data=bpy.data.armatures.new(name+' 13 FK');arm=bpy.data.objects.new('Rig • '+name,data);cl.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 def bone(n,a,b,parent=None):
  v=data.edit_bones.new(n);v.head=a;v.tail=b
  if parent:v.parent=data.edit_bones[parent]
 bone('Root',(0,0,.7),(0,0,1.32));bone('Head',(0,0,1.36),(0,0,1.76),'Root')
 for k,x in [('L',.43),('R',-.43)]:
  bone('Upperarm.'+k,(x,0,1.34),(x,0,1.10),'Root');bone('Lowerarm.'+k,(x,0,1.10),(x,0,.86),'Upperarm.'+k);bone('Hand.'+k,(x,0,.86),(x,0,.73),'Lowerarm.'+k)
  x*=.43;bone('Upperleg.'+k,(x,0,.77),(x,0,.45),'Root');bone('Lowerleg.'+k,(x,0,.45),(x,0,.15),'Upperleg.'+k);bone('Foot.'+k,(x,0,.15),(x,.12,.075),'Lowerleg.'+k)
 bpy.ops.object.mode_set(mode='OBJECT')
 def bind(o,b):
  bpy.context.view_layer.update();world=o.matrix_world.copy();o.parent=arm;o.parent_type='BONE';o.parent_bone=b;bpy.context.view_layer.update();o.matrix_world=world;return o
 def part(n,sz,loc,c,b,bev=.018):return bind(block(name+' '+n,sz,loc,c,bev),b)
 part('torse',(.59,.31,.63),(0,0,1.067),shirt,'Root',.035);part('cổ áo',(.22,.02,.11),(0,.165,1.34),'#ebdfc9','Root')
 part('nẹp áo',(.035,.024,.41),(.07,.173,1.03),'#d6cdb3','Root',.003)
 part('túi ngực',(.13,.025,.13),(-.135,.181,1.18),'#426775' if name=='LINH' else '#d6be91','Root',.008)
 part('thắt lưng',(.59,.315,.055),(0,0,.79),'#514c48','Root');part('khóa',(.072,.03,.054),(0,.16,.79),'#cfbb79','Root')
 part('đầu',(.475,.424,.442),(0,0,1.59),skin,'Head',.079)
 part('tóc',(.496,.436,.15),(0,-.009,1.79),hair,'Head',.047);part('mái lệch',(.32,.08,.1),(-.083,.2,1.735),hair,'Head',.027)
 part('tóc sau',(.495,.1,.26),(0,-.2,1.65),hair,'Head',.04)
 if name in ('LINH','MI','MẸ','CÔ'):
  z=1.60 if name=='MI' else 1.52
  for x in (-.21,.21):part('lọn',(.105,.18,.27),(x,-.085,z),hair,'Head',.035)
  part('dây cột',(.16,.08,.15),(0,-.235,1.7),'#d38544','Head')
 for x in (-.1,.1):
  part('mắt',(.045,.025,.065),(x,.207,1.602),dark,'Head',.012);part('sáng mắt',(.014,.011,.018),(x-.008,.222,1.619),'#fff2db','Head',.003);o=part('mày',(.077,.014,.021),(x,.211,1.675),hair,'Head',.005);o.rotation_euler.y+=(x*2 if mood=='alert' else -x*.6)
 mouth=bind(line('Nét miệng',[(-.056,.214,1.51),(0,.224,1.487 if mood!='alert' else 1.526),(.056,.214,1.512)],.010,dark),'Head')
 for k,x in [('L',.43),('R',-.43)]:
  part('tay áo',(.24,.31,.286),(x,0,1.226),shirt,'Upperarm.'+k);part('viền áo',(.244,.315,.052),(x,0,1.11),'#e3caa6','Upperarm.'+k);part('tay',(.21,.26,.22),(x,0,.99),skin,'Lowerarm.'+k);part('bàn tay',(.21,.245,.17),(x,0,.805),skin,'Hand.'+k)
  xx=x*.43;part('quần',(.337,.295,.344),(xx,0,.615),pants,'Upperleg.'+k);part('ống quần',(.31,.278,.316),(xx,0,.308),pants,'Lowerleg.'+k);part('giày',(.318,.389,.157),(xx,.052,.079),'#f2e5d0','Foot.'+k,.027);part('đế',(.32,.39,.045),(xx,.052,.027),'#b8976b','Foot.'+k,.009)
 if tool in ('white','gray'):
  part('phấn '+tool,(.058,.27,.06),(-.43,.12,.79),'#fff5d8' if tool=='white' else '#7b8795','Hand.R',.014)
 if tool=='cotton':
  part('que kẹo',(.028,.032,.39),(-.43,.115,.93),'#bb945c','Hand.R');bind(ico('kẹo bông',(-.43,.115,1.18),(.14,.13,.2),'#f38caa'),'Hand.R')
 if tool=='box':
  part('hộp phấn',(.25,.32,.08),(-.43,.13,.79),'#c29650','Hand.R')
  for ix in range(5):part('thỏi phấn',(.032,.19,.04),(-.51+ix*.04,.13,.85),'#fff3d4','Hand.R')
 assert all(arm.pose.bones.get(k) for k in FK)
 z=ground(*pos,3,'Sàn');arm.location=(*pos,z+.001);arm.rotation_euler.z=R(heading);arm.scale=(height,)*3;return arm
def play(a,start,last,action,travel=(0,0),phase=0):
 base=a.location.copy();n=7 if any(travel) else 5
 for i in range(n):
  t=i/(n-1);f=round(start+(last-start)*t);s=math.sin(t*math.pi*2+phase)
  p={'Head':(1.6*math.cos(3*t),4*s,0),'Upperarm.L':(3*s,1,1.8),'Upperarm.R':(-3*s,0,-1.8)}
  if action in ('mark','grow','garden','flowers','split','draw_white','draw_gray','gray','crack','open','lookline'):
   p.update({'Head':(12+7*s,3*s,0),'Upperarm.R':(-56-13*s,0,6),'Lowerarm.R':(-37-5*s,0,0),'Hand.R':(-8,3*s,0)})
  elif action in ('hello','give','box','cotton','cotton_end','call','offer','guide','gesture','newsign','joke','joke_end','treat'):
   p.update({'Upperarm.R':(-39-17*s,0,7),'Lowerarm.R':(-48+12*s,0,0),'Head':(0,6*s,-3)})
  elif action=='push':
   p.update({'Upperarm.R':(-69-10*s,0,4),'Upperarm.L':(-67-9*s,0,-4),'Lowerarm.R':(-12,0,0),'Lowerarm.L':(-13,0,0)})
  if any(travel):
   p.update({'Upperleg.R':(11*s,0,0),'Upperleg.L':(-11*s,0,0),'Lowerleg.R':(max(-11*s,0),0,0),'Lowerleg.L':(max(11*s,0),0,0)})
  pose(a,f,p,location=base+Vector((travel[0]*t,travel[1]*t,0)))
 return a
