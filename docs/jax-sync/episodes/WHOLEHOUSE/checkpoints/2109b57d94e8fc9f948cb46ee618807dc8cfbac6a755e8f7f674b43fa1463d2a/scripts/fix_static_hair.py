"""Source visual preflight repair only: no face, body, rig, outfit or camera changes. Static accessory corrected to actual native head dimensions and source f90 hair silhouette."""
import bpy as b,math,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent;F=Path(b.data.filepath);h=lambda p:hashlib.file_digest(open(p,'rb'),'sha256').hexdigest();old=h(F);assert old==__import__('os').environ['NATIVE_CAST_INPUT_SHA256']
S=b.context.scene;C=S.collection;head=b.data.objects['Mom Head'];orig_body=b.data.objects['Mom | Head'];assert orig_body.parent==head
# Static hair accessory ONLY from the preflight working copy. Keep original body and all native joints/Misc untouched.
for o in list(head.children):
 if o.name.startswith('Mom source static '):b.data.objects.remove(o,do_unlink=True)
def mat(n,c):
 m=b.data.materials.new(n);m.use_nodes=True;rgb=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4));m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.80;return m
m=mat('Mom source icy blue static corrected','a7c4d9');ml=mat('Mom source blue hair light strands','b4cddd');md=mat('Mom source blue hair shadow strands','92b0c7')
def mesh(n,v,f,ma):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.update();o=b.data.objects.new(n,d);C.objects.link(o);o.parent=head;d.materials.append(ma)
 for p in d.polygons:p.use_smooth=True
 return o
# Actual native head bbox z[-.101,1.101], x/y ±.599. New full cap external to this geometry, closed top; source center exposed face and long pale blue sides.
N=64;vv=[(0,0,1.285)];ff=[]
for j in range(5):
 for i in range(N):
  a=i*math.tau/N;x=math.cos(a);y=math.sin(a);front=max(0,-y);center=math.exp(-(x/.54)**4);low=.055+.79*front*center;rad=[.30,.58,.71,.73,.72][j];z=[1.255,1.18,1.055,.91,low][j];vv.append((rad*x,rad*y*.96,z+.012*math.cos(5*a)))
for i in range(N):ff.append((0,1+i,1+(i+1)%N))
for j in range(4):
 for i in range(N):k=1+j*N+i;ff.append((k,1+j*N+(i+1)%N,1+(j+1)*N+(i+1)%N,k+N))
mesh('Mom source static corrected closed crown',vv,ff,m)
# Actual source center part and symmetric long, softened side locks to shoulder, no face surface overlap in eye center.
for side in (-1,1):
 for i in range(5):
  f=i/4;pt=[(side*(.39+.20*f),-.54+.07*f,1.095-.07*f),(side*(.47+.16*f),-.59+.12*f,.78),(side*(.59+.08*f),-.52+.10*f,.22),(side*(.61+.08*f),-.40+.11*f,-.30+.035*i)];v=[];faces=[]
  for j,(x,y,z) in enumerate(pt):w=.085-.01*j;v.extend([(x-side*w,y-.022,z),(x+side*w,y+.028,z)])
  for j in range(3):faces.append((2*j,2*j+1,2*j+3,2*j+2))
  o=mesh('Mom source static corrected side hair '+str(side)+' '+str(i),v,faces,[m,ml,md,m,ml][i]);so=o.modifiers.new('Static hair ribbon source thickness','SOLIDIFY');so.thickness=.025
 for j in range(4):
  x=side*(.57+.015*j);y=.08+.13*j;v=[(x-.105,y,.85),(x+.105,y,.85),(x+.105,y+.065,-.28),(x-.105,y+.065,-.28)];o=mesh('Mom source static corrected back hair '+str(side)+' '+str(j),v,[(0,1,2,3)],m if j%2==0 else md);o.modifiers.new('Static hair edge','SOLIDIFY').thickness=.025
assert h(F)==old;S.frame_set(1);b.context.view_layer.update();out=O/'native/WHOLEHOUSE-recovery-native-cast-preflight-hair-corrected.blend';b.ops.wm.save_as_mainfile(filepath=str(out),compress=True);p=O/'native/actual-recovered-native-cast-hair-repair.json';p.write_text(json.dumps({'original_preflight_native_SHA256':old,'corrected_native_SHA256':h(out),'source_actual_frame_f0090':{'path':'source/context-native-1080/f0090.png','sha256':h(R/'source/context-native-1080/f0090.png')},'actual_native_previous_front_render':{'path':'handoff/cast/render/recovered-multi-cast-front-native.png','sha256':h(O/'render/recovered-multi-cast-front-native.png')},'repair':'Previous actual native front source Mom scalp exposed and bangs obscured face; actual head dimensions tested, new external closed source pale-blue cap and shoulder-side locks, same fixed Head joint and exact existing Misc. No geometry change original body, skeleton, expression node or costume.'},indent=2));print('ACTUAL corrected static Mom hair native checkpoint',h(out),flush=True)
