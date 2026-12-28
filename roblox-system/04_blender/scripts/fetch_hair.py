"""Roblox free rigid official hair; parse XML data only, never scripts."""
from fetch_roblox import contents,AS
from pathlib import Path
import xml.etree.ElementTree as ET,re,json,struct,sys,io
from PIL import Image
HAIR={1103003368:'Orange Beanie with Black Hair',2956239660:'Belle Of Belfast Long Red Hair',376548738:'Brown Charmer Hair'}
def xyz(el,default=(0,0,0)):return [float(el.findtext(k)) for k in 'XYZ'] if el is not None else list(default)
def asset(content):
 u=content.findtext('url') if content is not None else None
 m=re.search(r'(?:id=|rbxassetid://)(\d+)',u or '')
 if not m:raise ValueError('Thiếu asset id.')
 return int(m.group(1))
def parse_mesh(raw):
 version,body=raw.split(b'\n',1);v=version.decode().strip()
 if v in ('version 1.00','version 1.01'):
  count,text=body.split(b'\n',1);n=int(count.strip());tuples=re.findall(rb'\[([^\]]+)\]',text)
  if len(tuples)!=n*9:raise ValueError('Số tuple mesh không chính xác.')
  vv=[tuple(float(c) for c in s.split(b',')) for s in tuples]
  pos=[];uv=[];faces=[]
  for i in range(0,len(vv),9):
   base=len(pos);faces.append([base,base+1,base+2])
   for j in (0,3,6):
    pos.append([e*(.5 if v=='version 1.00' else 1.) for e in vv[i+j]]);uv.append([vv[i+j+2][0],1-vv[i+j+2][1]])
  return pos,uv,faces,v
 if v=='version 2.00':
  h,szv,szf,nv,nf=struct.unpack_from('<HBBII',body,0)
  if h<12 or szv not in (36,40) or szf!=12 or h+nv*szv+nf*szf>len(body):raise ValueError('Header binary mesh không hợp lệ')
  pos=[];uv=[]
  for i in range(nv):
   x,y,z,nx,ny,nz,u,w=struct.unpack_from('<8f',body,h+i*szv);pos.append([x,y,z]);uv.append([u,1-w])
  faces=[list(struct.unpack_from('<3I',body,h+nv*szv+i*szf)) for i in range(nf)]
  if max(max(f) for f in faces)>=nv:raise ValueError('Index mesh không hợp lệ')
  return pos,uv,faces,v
 raise ValueError('Chưa hỗ trợ định dạng '+v+'; không thay mesh khác ngầm.')
def main():
 for ident,name in HAIR.items():
  target=AS/'hair'/str(ident);target.mkdir(parents=True,exist_ok=True);d=ET.fromstring(contents(ident))
  mesh=d.find(".//Item[@class='SpecialMesh']/Properties")
  if mesh is None:raise ValueError(name+' không phải SpecialMesh rigid.')
  meshid=asset(mesh.find("Content[@name='MeshId']"));texid=asset(mesh.find("Content[@name='TextureId']"))
  att=None
  for a in d.findall(".//Item[@class='Attachment']/Properties"):
   if a.findtext("string[@name='Name']") in ('HairAttachment','HatAttachment'):att=a
  if att is None:raise ValueError('Không có attachment được hỗ trợ.')
  cf=att.find("CoordinateFrame[@name='CFrame']")
  rot=[[float(cf.findtext('R%d%d'%(i,j))) for j in range(3)] for i in range(3)]
  pos,uv,faces,v=parse_mesh(contents(meshid));r={'id':ident,'name':name,'author':'Roblox','url':f'https://www.roblox.com/catalog/{ident}','mesh_id':meshid,'texture_id':texid,'scale':xyz(mesh.find("Vector3[@name='Scale']"),(1,1,1)),'offset':xyz(mesh.find("Vector3[@name='Offset']")),'attachment':{'name':att.findtext("string[@name='Name']"),'pos':xyz(cf),'rot':rot},'version':v,'vertices':pos,'uvs':uv,'faces':faces}
  im=Image.open(io.BytesIO(contents(texid)));im.convert('RGBA').save(target/'texture.png')
  (target/'hair.json').write_text(json.dumps(r,separators=(',',':')));print(name,v,len(faces),'triangles',flush=True)
if __name__=='__main__':main()
