"""Xuất các khối cùng mẫu cảnh sang place XML của Studio. Không có Script/Remote/âm thanh."""
import json,math,sys,xml.etree.ElementTree as E
from pathlib import Path
D=json.loads(Path(sys.argv[1]).read_text(encoding='utf8'));root=E.Element('roblox',version='4');ref=0
def prop(ps,tag,name,val=None):
 x=E.SubElement(ps,tag,name=name)
 if val is not None:x.text=str(val)
 return x
def item(parent,cls,name):
 global ref
 ref+=1; node=E.SubElement(parent,'Item',{'class':cls,'referent':'RBX'+str(ref)});ps=E.SubElement(node,'Properties');prop(ps,'string','Name',name);return node,ps
def vec(ps,name,v,tag='Vector3'):
 el=prop(ps,tag,name)
 for k,x in zip('XYZ',v):E.SubElement(el,k).text=str(round(x,6))
def rgb(ps,name,h):
 c=[int(h[i:i+2],16)/255 for i in (1,3,5)];v=prop(ps,'Color3',name)
 for k,x in zip('RGB',c):E.SubElement(v,k).text=str(x)
def matrix(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def euler(rx,ry,rz):
 x,y,z=map(math.radians,(rx,ry,rz));c=math.cos;s=math.sin;return matrix(matrix([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]],[[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]]),[[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])
B=[[1,0,0],[0,0,1],[0,-1,0]];BT=list(zip(*B));S=3.5714
world,wp=item(root,'Workspace','Workspace');scene,sp=item(world,'Model',D['title']);groups={}
def group(k):
 if k not in groups:groups[k]=item(scene,'Folder',k)[0]
 return groups[k]
def part(name,p,size,rot,color,shape,group_name,trans=0):
 n,ps=item(group(group_name),'Part',name);prop(ps,'bool','Anchored','true');prop(ps,'bool','CanCollide','false' if trans==1 else 'true');prop(ps,'float','Transparency',trans)
 x,y,z=p;cf=prop(ps,'CoordinateFrame','CFrame');v=(x*S,z*S,-y*S)
 M=matrix(matrix(B,euler(*rot)),BT)
 sx,sy,sz=size;sizes=(sx,sz,sy)
 if shape=='cyl':M=matrix(M,[[0,-1,0],[1,0,0],[0,0,1]]);sizes=(sz,sx,sy)
 for k,u in zip('XYZ',v):E.SubElement(cf,k).text=str(round(u,6))
 for i,row in enumerate(M):
  for j,a in enumerate(row):E.SubElement(cf,f'R{i}{j}').text=str(round(a,8))
 vec(ps,'size',[max(.05,f*S) for f in sizes]);prop(ps,'Color3uint8','Color3uint8',0xff000000|int(color[1:],16));prop(ps,'token','shape',1 if shape=='box' else 2 if shape=='cyl' else 0);prop(ps,'token','TopSurface',0);prop(ps,'token','BottomSurface',0);return n
for a in D['pieces']:part(a['n'],a['p'],a['s'],a.get('rot',[0,0,0]),D['materials'][a['mat']],a['shape'],a.get('group','Décor'))
for k,p in D['anchors'].items():part('Anchor_'+k,p,[.12]*3,[0]*3,'#ffee00','box','Mốc quay',1)
for lab in D.get('labels',[]):
 x,y,z=lab['p'];s=lab['size'];w=lab.get('w',max(1,s*len(lab['text'])*.7));n=part(lab['text'],[x,y,z],[w,.025,s*1.4],[0,0,0],'#111111','box','Biển chữ',1)
 gui,gp=item(n,'SurfaceGui','Nội dung');prop(gp,'token','Face',2);prop(gp,'token','SizingMode',1);prop(gp,'float','PixelsPerStud',40)
 t,tp=item(gui,'TextLabel','Chữ');prop(tp,'string','Text',lab['text']);prop(tp,'float','BackgroundTransparency',1);prop(tp,'bool','TextScaled','true');rgb(tp,'TextColor3',D['materials'][lab['mat']]);u=prop(tp,'UDim2','Size')
 for k,val in [('XS',1),('XO',0),('YS',1),('YO',0)]:E.SubElement(u,k).text=str(val)
# Đặt máy quay mở file theo chính góc cảnh (Blender -Z nhìn, Studio -Z nhìn).
def unit(v):
 l=math.sqrt(sum(t*t for t in v));return [i/l for i in v]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def worldpos(v):return [v[0]*S,v[2]*S,-v[1]*S]
first=next(iter(D['cameras'].values()));eye=worldpos(first['loc']);target=worldpos(first['look']);back=unit([a-b for a,b in zip(eye,target)]);right=unit(cross([0,1,0],back));up=cross(back,right)
cam,cp=item(world,'Camera','Camera');cf=prop(cp,'CoordinateFrame','CFrame');prop(wp,'Ref','CurrentCamera',cam.get('referent'));prop(cp,'float','FieldOfView',54)
for k,v in zip('XYZ',eye):E.SubElement(cf,k).text=str(v)
for i in range(3):
 for j,col in enumerate([right,up,back]):E.SubElement(cf,f'R{i}{j}').text=str(col[i])
l,lp=item(root,'Lighting','Lighting');prop(lp,'float','ClockTime',8);prop(lp,'float','Brightness',2.2);rgb(lp,'Ambient','#7b8089');rgb(lp,'OutdoorAmbient','#aaaaa4')
out=Path(sys.argv[2]);E.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True);print(out)
