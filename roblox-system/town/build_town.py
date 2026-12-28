"""Bến Giờ, một trường quay ven sông. Chạy lại để tái tạo đúng cùng hình học."""
import json,math,random
from pathlib import Path
R=random.Random(717);P=[];T=[];G='Địa hình';m={
'ivory':'#f1e2bd','paper':'#fff2d8','ochre':'#c88d44','sand':'#d7bd8d','cafe':'#d58768','brick':'#a75d45','teal':'#316b65','sage':'#76988a','ink':'#253f46','glass':'#36565c','lit':'#f7ce88','asphalt':'#555d60','curb':'#c1b5a6','tile':'#b59b81','water':'#53928d','wake':'#8fb6a6','iron':'#263d40','metal':'#536a68','rail':'#ada894','roof':'#984a37','roofhi':'#b76542','leaf':'#58764d','leafhi':'#7e9259','leafdk':'#3e654c','bark':'#67503b','red':'#b64f3d','gold':'#e4aa46','blue':'#607e92','cream':'#ded3af','far':'#748e87','hill':'#7b977d','hill2':'#a4af8a','chalk':'#e8e0bd','dark':'#203737'}
def piece(tag,x,y,z,w,d,h,mat,shape='box',rot=(0,0,0)):
 P.append({'n':tag+'_'+str(len(P)),'group':G,'shape':shape,'p':[round(x,4),round(y,4),round(z,4)],'s':[round(w,4),round(d,4),round(h,4)],'mat':mat,'rot':[round(v,4) for v in rot]})
def b(t,x,y,z,w,d,h,m,rot=(0,0,0)):piece(t,x,y,z,w,d,h,m,rot=rot)
def cyl(t,x,y,z,w,d,h,m,rot=(0,0,0)):piece(t,x,y,z,w,d,h,m,'cyl',rot)
def ball(t,x,y,z,w,d,h,m):piece(t,x,y,z,w,d,h,m,'ball')
def label(txt,x,y,z,s,mat,w=None):T.append({'text':txt,'p':[x,y,z],'size':s,'mat':mat,'w':w or max(s*len(txt)*.69,1)})
def line(t,a,bp,thick,mat):
 dx,dy,dz=[q-p for p,q in zip(a,bp)];L=math.sqrt(dx*dx+dy*dy+dz*dz);v=math.degrees(math.acos(dz/L));yaw=math.degrees(math.atan2(dy,dx))
 cyl(t,*[(p+q)/2 for p,q in zip(a,bp)],thick,thick,L,mat,(0,v,yaw))
def ground(): 
 global G
 G='01 · Bờ sông và đường'
 b('Đất',0,32,-.9,175,70,1.8,'leaf');b('Sông',0,-23,-.69,180,45,.3,'water')
 b('Nền đường',0,.6,.035,114,5.65,.07,'asphalt')
 for y in (-3.5,4.42):
  b('Vỉa hè',0,y,.13,114,2.9,.26,'tile')
  for x in range(-55,56,2):b('Viên bó vỉa',x,y+(1.43 if y<0 else -1.43),.18,1.95,.22,.30,'curb')
 for x in range(-51,53,4):b('Sơn tim đường',x,.6,.081,2,.095,.014,'sand')
 for y in [-1.9,3.1]:b('Sọc mép',0,y,.086,110,.09,.01,'chalk')
 for x in [14,15,-14]:
  for j in range(6):b('Vạch đi bộ',x,-1.43+j*.8,.09,.45,.41,.01,'chalk')
 b('Kè',0,-5.15,-.26,115,.47,1,'brick');b('Đá kè',0,-5.15,.24,115,.58,.12,'curb')
 for x in range(-53,54,3):
  if -14<x<-6:continue
  b('Trụ lan can',x,-4.96,.8,.16,.16,1.2,'ivory')
  for z in (.78,1.32):b('Lan can',x+1.5,-4.96,z,3,.07,.07,'teal')
 for _ in range(190):
  x=R.uniform(-58,58);y=R.uniform(-32,-6)
  b('Gợn nước',x,y,-.534,R.uniform(.1,2.1),R.uniform(.018,.055),.008,'wake')
def win(x,y,z,w,h):
 b('Khung cửa sổ',x,y,z,w+.19,.18,h+.19,'ivory');b('Kính',x,y-.105,z,w,.035,h,'glass')
 b('Đố đứng',x,y-.14,z,.074,.06,h,'sage');b('Đố ngang',x,y-.14,z+h*.10,w,.06,.075,'sage')
 b('Bậu',x,y-.02,z-h/2-.12,w+.35,.32,.13,'sand')
def shop(x,w,h,wall,roof,name,sub,shade):
 global G
 G='03 · '+name;front=5.75;dep=5.4;y=front+dep/2
 b('Vỏ công trình',x,y,(h+.28)/2,w,dep,h-.28,wall)
 for z in (.6,3.82,h-.23,h+.08):b('Phào mặt phố',x,front-.03,z,w+.18,.27,.17,'ivory')
 b('Mái sân thượng',x,y,h+.17,w+.45,dep+.45,.26,roof);b('Diềm mái',x,front-.2,h+.31,w+.48,.19,.25,'ivory')
 for xx in [x-w/2+.2,x+w/2-.2]:
  b('Trụ ốp',xx,front-.08,(h+.3)/2,.35,.34,h-.22,'ivory')
 bays=round(w/2.1)
 for k in range(bays):
  xx=x-w/2+(k+.5)*w/bays
  win(xx,front-.13,h-1.48,1.27,1.56)
  b('Cửa hiệu',xx,front-.11,1.68,w/bays-.35,.12,2.49,'glass');b('Khung đứng',xx,front-.19,1.7,.07,.08,2.55,'ivory')
  b('Chân cửa',xx,front-.2,.45,w/bays-.33,.07,.18,shade)
 b('Bảng tên',x,front-.31,3.45,w-.17,.27,.69,shade);label(name,x,front-.46,3.44,min(.64,w/(len(name)*.69)), 'paper',w-.2)
 b('Hộp mái hiên',x,front-.61,2.94,w-.2,1.15,.13,shade,(-8,0,0))
 stripe=(w-.2)/max(5,round(w/.47))
 for j in range(round((w-.2)/stripe)):
  xx=x-w/2+.1+(j+.5)*stripe
  b('Sọc mái',xx,front-.65,2.964,stripe*.99,1.12,.10,shade if j%2 else 'paper',(-8,0,0));b('Diềm vải',xx,front-1.19,2.80,stripe,.09,.20,shade if j%2 else 'paper')
 if sub:label(sub,x,front-.14,h-.46,.26,'ink',w-.8)
 # Bồn hoa / chậu cây
 for xx in [x-w/2+.48,x+w/2-.48]:
  cyl('Chậu',xx,front-.74,.55,.42,.42,.54,'roof');ball('Bụi lá',xx,front-.74,1.03,.64,.58,.72,'leaf')
def station():
 global G
 G='02 · Ga Bến Giờ';x=-5.1;front=5.8;w=12
 b('Thân ga',x,8.75,2.35,w,5.9,4.18,'ochre');b('Chân bệ',x,8.70,.46,w+.15,6,.34,'sand')
 for j in range(2):
  a=1 if j==0 else -1;b('Mái ngói dốc',x,8.78+a*1.58,4.95,w+.8,3.55,.25,'roof',(a*-21,0,0))
 for xx in [x-w/2+i*.42 for i in range(29)]:
  for j in [-1,1]:b('Gân mái',xx,8.78+j*1.58,5.10,.035,3.4,.065,'roofhi',(-j*21,0,0))
 for ss in [-1,1]:
  for k in [2.35,4.6]:win(x+ss*k,front-.1,2.31,1.31,2.21)
 b('Tháp',x,6.4,4.25,2.65,2.88,8.07,'ochre')
 for ss in [-1,1]:b('Gờ tháp',x+ss*1.22,4.94,4.70,.20,.20,6.65,'ivory')
 b('Cửa ga',x,4.92,1.65,1.64,.14,2.67,'teal');b('Chia cửa',x,4.81,1.6,.09,.09,2.6,'ivory')
 b('Hộp chữ',x,4.79,3.63,2.68,.3,.64,'teal');label('BẾN GIỜ',x,4.625,3.64,.47,'paper',2.56)
 for z,sw in [(5.02,2.90),(7.81,2.98),(8.23,3.05)]:b('Phào tháp',x,6.35,z,sw,3.14,.18,'ivory')
 for rad,mat,yy in [(1.83,'ink',4.82),(1.64,'ivory',4.75)]:
  cyl('Mặt đồng hồ',x,yy,6.54,rad,rad,.11,mat,(90,0,0))
 for i in range(12):
  ang=math.radians(i*30);b('Vạch đồng hồ',x+.69*math.sin(ang),4.67,6.54+.69*math.cos(ang),.055,.048,.14,'ink',(0,i*30,0))
 for minutes,L in [(17,.56),(36.42,.40)]:
  ang=math.radians(minutes*6);line('Kim 07:17',(x,4.62,6.54),(x+L*math.sin(ang),4.62,6.54+L*math.cos(ang)),.055,'ink')
 for l in range(5):b('Chóp tháp',x,6.34,8.47+l*.19,3.05-l*.52,3.22-l*.54,.2,'teal')
 cyl('Cột cờ',x,6.33,9.88,.078,.078,1.05,'iron');b('Cờ hiệu',x+.33,6.34,10.13,.66,.06,.34,'red')
def tree(x,y,sc=1):
 global G
 G='06 · Cây và sinh hoạt';cyl('Gốc cây',x,y,1.47*sc,.30*sc,.30*sc,2.4*sc,'bark')
 for dx,dy,dz in [(-.7,.28,3.01),(.65,-.2,3.17),(0,.5,3.76),(0,-.35,3.65)]:ball('Tán lá',x+dx*sc,y+dy*sc,.25+dz*sc,2.47*sc,2.22*sc,2.16*sc,R.choice(['leaf','leafhi','leafdk']))
def lamp(x,y):
 global G
 G='06 · Cây và sinh hoạt';cyl('Đế đèn',x,y,.49,.35,.35,.48,'iron');cyl('Cột đèn',x,y,1.8,.105,.105,3.2,'teal')
 line('Tay đèn',(x,y,3.38),(x+.48,y,3.55),.09,'teal');b('Đèn',x+.48,y,3.39,.38,.34,.31,'lit');b('Chụp đèn',x+.48,y,3.57,.52,.46,.08,'iron')
def bench(x,y):
 b('Ghế gỗ',x,y,.72,1.4,.44,.10,'roofhi');b('Tựa ghế',x,y+.20,1.03,1.4,.08,.33,'roofhi')
 for xx in [x-.52,x+.52]:b('Chân ghế',xx,y,.48,.09,.38,.47,'iron')
def bus():
 global G
 G='04 · Xe tuyến 07';x=5.8;y=.1
 b('Gầm xe',x,y,.73,4.70,1.7,.40,'ink');b('Thân xe',x,y,1.15,4.9,1.8,.87,'teal');b('Nửa trên',x,y,1.86,4.82,1.78,.90,'ivory');b('Nóc',x,y,2.37,4.98,1.91,.19,'teal');b('Sọc vàng',x,y-.915,1.26,4.86,.03,.12,'gold')
 for j in range(6):
  xx=x-1.96+j*.76
  for sy in (-1,1):b('Kính xe',xx,y+sy*.902,1.91,.65,.035,.65,'glass')
 b('Kính trước',x+2.42,y,1.89,.04,1.43,.61,'glass')
 for xx in (x-1.43,x+1.43):
  for yy in (y-.92,y+.92):
   cyl('Lốp',xx,yy,.56,.78,.78,.22,'ink',(90,0,0));cyl('Mâm',xx,yy+(-.13 if yy<y else .13),.56,.40,.40,.045,'ivory',(90,0,0))
 for yy in (y-.62,y+.62):b('Đèn pha',x+2.46,yy,1.06,.04,.26,.15,'lit')
 label('07 • BẾN GIỜ',x,y-.936,1.07,.20,'paper',2.24)
def ferry():
 global G
 G='05 · Bến đò';x=-8.55;y=-6.5
 for i in range(17):b('Ván cầu tàu',x+i*.32-2.5,y,.12,.30,2.31,.14,'bark')
 for xx in (x-2.55,x+2.7):
  for yy in (y-.95,y+.95):cyl('Cọc bến',xx,yy,-.14,.21,.21,1.1,'bark')
 x=-6.75;y=-8.65
 b('Thân đò',x,y,-.10,5.85,1.51,.46,'teal');b('Lòng đò',x,y,.145,5.48,1.30,.12,'sand')
 for dx in [-2.65,2.65]:b('Mũi đò',x+dx,y,.08,.84,1.1,.29,'roofhi')
 for dx in [-1.65,1.65]:
  for dy in [-.56,.56]:b('Trụ mái đò',x+dx,y+dy,.83,.085,.085,1.31,'metal')
 b('Mui đò',x,y,1.54,3.9,1.49,.17,'gold');b('Bảng đò',x,y-.759,1.45,2.41,.07,.31,'teal');label('ĐÒ NGANG',x,y-.81,1.46,.20,'ivory',1.7)
def sidewalk():
 global G
 G='06 · Cây và sinh hoạt'
 for x,y,sc in [(-18,4.0,1.15),(-12.7,-3.7,.96),(13.5,4.0,1.12),(17.9,-3.9,1),(-23,-4,1.06),(23,4.4,1.21),(-22,7.8,1.42),(20,12,1.6)]:tree(x,y,sc)
 for x in [-21,-11.2,-.2,12.1,23.8]:lamp(x,-3.5)
 for x in [-10,2,11]:bench(x,-3.36)
 for x,y in [(1,4.6),(2.9,4.4),(11.2,4.3)]:
  cyl('Bàn cà phê',x,y,.99,.72,.72,.08,'ivory');cyl('Chân bàn',x,y,.62,.09,.09,.72,'teal')
  for dx in [-.56,.56]:b('Ghế đẩu',x+dx,y,.65,.38,.38,.11,'teal');b('Đế ghế',x+dx,y,.43,.18,.18,.36,'iron')
 # Quầy vé ven bến và bảng giờ.
 for xx in [-9.9,-8.0]:b('Trụ bảng giờ',xx,-3.7,1.37,.09,.09,2.2,'teal')
 b('Bảng giờ đò',-8.95,-3.69,1.93,2.13,.13,1.13,'teal')
 label('BẾN ĐÒ  07',-8.95,-3.77,2.15,.255,'paper',1.8);label('07:17   /   07:47',-8.95,-3.77,1.79,.18,'paper',1.86)
 for x in range(-18,15,4):
  z=5.65-.18*math.sin((x+18)*.16);zz=5.65-.18*math.sin((x+22)*.16);line('Dây cờ',(x,3.25,z),(x+4,3.25,zz),.025,'ink')
  for j in range(3):
   xx=x+(j+.5)*1.24;b('Cờ phố',xx,3.25,z-.22,.26,.04,.36,['gold','paper','red','sage'][(x+j)%4],(0,-7,0))
def background():
 global G
 G='08 · Phố xa'
 for j in range(14):
  x=-44+j*6.8;h=R.uniform(4.0,9.0);w=R.uniform(5.2,7.4)
  b('Nhà phố xa',x,19,h/2,w,5,h,R.choice(['far','sage','cream','sand','blue']));b('Mái nhà xa',x,19,h+.14,w+.3,5.3,.28,'far')
  for xx in [x-w*.25,x+w*.25]:
   for z in [h-.96,h-2.52]:b('Cửa sổ xa',xx,16.47,z,.9,.04,1.04,'glass')
 for i in range(13):ball('Đồi',-85+i*15,52+R.uniform(-5,5),0,R.uniform(33,46),25,R.uniform(11,23),'hill2' if i%3 else 'hill')
ground();station();shop(-16.0,9.45,7.65,'sage','teal','BƯU ĐIỆN','BƯU CỤC  •  1931','teal');shop(4.1,6.3,6.79,'cafe','roof','CÀ PHÊ MAI','CÀ PHÊ RANG XAY','teal');shop(10.9,6.7,7.67,'sand','teal','RẠP ÁNH SAO','PHÒNG CHIẾU 02','red');shop(19.1,8.7,6.11,'sage','roof','TIỆM SÁCH','SÁCH CŨ & MỚI','teal');shop(-25,7.9,6.2,'cafe','roof','TẠP HÓA','','red')
bus();ferry();sidewalk();background()
m.update({'skin':'#b9835d','skin2':'#d39a74','navy':'#34495a','linen':'#c7afa1','hair':'#3d3430','mint':'#839780','melon':'#cc7950','orange':'#e19539'})
def inhabitant(x,y,base,jersey,axis=0,s=1,role=''):
 global G
 G='07 · Người trong phố'
 a=math.radians(axis)
 def q(name,dx,dy,z,w,d,h,mat,pitch=0,roll=0):
  b(name,x+s*(dx*math.cos(a)-dy*math.sin(a)),y+s*(dx*math.sin(a)+dy*math.cos(a)),base+s*z,w*s,d*s,h*s,mat,(pitch,roll,axis))
 q('Thân áo',0,0,1.06,.61,.31,.65,jersey)
 for side in [-1,1]:
  q('Tay',side*.405,0,1.07,.21,.27,.59,'skin2',-10 if side>0 else 5,side*-6)
  q('Ống tay',side*.38,0,1.27,.23,.31,.25,jersey)
  q('Chân',side*.157,side*.055,.43,.275,.27,.69,'navy',side*-5)
  q('Giày',side*.157,side*.055-.03,.092,.28,.34,.16,'dark')
 q('Đầu',0,0,1.58,.4,.37,.43,'skin2');q('Tóc',0,.008,1.78,.425,.38,.14,'hair')
 q('Mắt',-.10,-.19,1.61,.033,.018,.05,'dark');q('Mắt',.10,-.19,1.61,.033,.018,.05,'dark')
 if role=='cap':q('Mũ',0,0,1.845,.45,.43,.14,'red');q('Lưỡi trai',0,-.16,1.81,.46,.26,.035,'red')
 if role=='bag':q('Túi đưa thư',.30,-.09,.92,.26,.36,.32,'bark');q('Quai túi',.11,-.176,1.10,.065,.035,.62,'bark',0,25)
 if role=='hat':
  q('Vành nón',0,0,1.83,.65,.58,.065,'sand');q('Chóp nón',0,0,1.91,.38,.33,.16,'sand')
def small_details():
 global G
 for args in [(-8.1,4.0,.26,'blue',-28,1,'bag'),(-5.85,3.73,.26,'ivory',29,.93,'hat'),(7.8,3.48,.26,'sage',-50,.95,'cap'),(-9.26,-6.67,.20,'red',-19,.99,'hat'),(-14.6,3.7,.26,'gold',23,1,'bag'),(13.8,-3.39,.26,'roof',100,.91,'cap'),(-1.6,-3.9,.26,'sage',-100,.94,'bag'),(-20,3.9,.26,'teal',15,1,'hat')]:inhabitant(*args)
 G='06 · Cây và sinh hoạt'
 # Xe trái cây gỗ ở bưu điện
 x=-11.6;y=3.68;b('Quầy trái cây',x,y,.79,1.65,.87,.61,'bark');b('Vải phủ',x,y,1.13,1.84,1.02,.12,'sand')
 for dx in [-.68,.68]:
  b('Trụ xe đẩy',x+dx,y,.55,.08,.64,.77,'bark');b('Trụ mái',x+dx,y,1.81,.07,.07,1.45,'bark')
 b('Mui chợ',x,y,2.57,2.06,1.24,.13,'gold',(-8,0,0))
 for k in range(19):
  xx=x+(k%6)*.25-.63;yy=y+(k//6)*.19-.28;ball('Trái cây',xx,yy,1.24,.21,.21,.20,'orange' if k%3 else 'leafhi')
 # Bồn nước, ăng-ten và rìa nhà; khác biệt từng mái.
 for x,y,h in [(-17,9.1,8.0),(18.6,9.5,6.5)]:
  for dx in [-.52,.52]:
   for dy in [-.45,.45]:b('Chân bồn',x+dx,y+dy,h+.45,.09,.09,.8,'iron')
  cyl('Bồn nước mái',x,y,h+1.20,1.46,1.46,1.04,'metal')
  for dz in [-.39,.33]:cyl('Gân bồn nước',x,y,h+1.2+dz,1.49,1.49,.06,'rail')
 for x,z in [(4.7,7.2),(11.8,8.1),(-15.1,8.1)]:
  cyl('Cột ăng ten',x,9,z+.85,.06,.06,1.69,'iron')
  for i in range(5):b('Râu ăng ten',x,9+(i-2)*.17,z+1.55,.58+.10*i,.035,.035,'rail')
small_details()
D={'schema':1,'id':'ben-gio','title':'Bến Giờ • 07:17','materials':m,'pieces':P,'labels':T,'anchors':{'hero':[.18,4.2,.26],'ga_truoc':[-5.1,4,.26],'cafe_truoc':[4.1,4,.26],'ben_do':[-8.75,-5.95,.19],'tram_xe':[9.6,3.8,.26],'duong_pho':[0,.6,.08]},'lights':{'sun':[35,-28,-37],'power':3.5},'cameras':{'toan-canh':{'loc':[15,-38,16],'look':[-.8,5,3.8],'lens':39,'res':[1440,900]},'goc-doc':{'loc':[-9.4,-14.4,3.8],'look':[-4.8,5.5,4.25],'lens':38,'res':[810,1440]},'can-nhan-vat':{'loc':[.3,.23,1.58],'look':[.15,4.2,1.45],'lens':44,'res':[675,1000]}},'cast':[{'name':'An','p':[.18,4.2,.26],'heading':180,'color':'#dc763d','face':'Cheerful Grin.png'}]}
D['edit']={'SH01':'goc-doc','SH02':'can-nhan-vat'}
out=Path(__file__).with_name('ben-gio.json');out.write_text(json.dumps(D,ensure_ascii=False,separators=(',',':')),encoding='utf8');print(len(P),'khối',len(T),'biển')
