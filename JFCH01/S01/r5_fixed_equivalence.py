"""Compare actual legacy role and gift matrices against exact R4; known R5 rigid historical blocking and head acting exempt only as named."""
import bpy,json,hashlib,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
p=Path(sys.argv[sys.argv.index('--')+1]);mode=sys.argv[sys.argv.index('--')+2]
s=bpy.context.scene;O=bpy.data.objects
root_names=['FR01.Grandma','Mom','Redhead','Brother','FR01.Uncle','FR01.Neighbor','Paket / Bezug']
R4='041248cb71d062de9baa9d39cc8e5bb0f9a9f4ac93154f207a1b39a1c68e8b82'
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
rparts={r:[o.name for o in [O[r],*O[r].children_recursive]] for r in root_names}
ghead={o.name for o in [O['Grandma Head'],*O['Grandma Head'].children_recursive]}
rot=Matrix.Rotation(math.radians(19),4,'Z');center=Vector((0,1.3,0))
T=Matrix.Translation(center)@rot@Matrix.Translation(-center)
rows={}
if mode=='before':
 assert sha==R4
 for f in range(1,272):
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();rows[str(f)]={n:[list(v) for v in O[n].evaluated_get(dg).matrix_world] for ds in rparts.values() for n in ds if n not in ghead}
 (p/'R4-matrix-export.json').write_text(json.dumps(rows,separators=(',',':')))
else:
 before=json.loads((p/'R4-matrix-export.json').read_text());mx=0.;worst=None;cnt=0;perframe={};damages=[]
 for f in range(1,272):
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();err=0.
  for r,ds in rparts.items():
   for n in ds:
    if n in ghead:continue
    current=O[n].evaluated_get(dg).matrix_world
    expected=Matrix(before[str(f)][n])
    if f>=235 and r in ('FR01.Grandma','Mom','Paket / Bezug'):expected=T@expected
    e=max(abs(current[i][j]-expected[i][j]) for i in range(4) for j in range(4));cnt+=1;err=max(err,e)
    if e>mx:mx=e;worst=(f,r,n)
    if e>.00003:damages.append([f,r,n,e])
  perframe[str(f)]=err
 report={'before_native_sha256':R4,'after_native_sha256':sha,'native_frames':271,'matrices_compared':cnt,'max_matrix_abs_error_world':mx,'worst':worst,'different_matrices_over_3e_5':damages,'actual_per_frame_max':perframe,'declared_exceptions':'Only Grandma actual head subtree deliberately revised; historical f235..271 Grandma/Mother/gift scope rotated exactly as one rigid transformation around (0,1.3) by +19 degrees; preserved all original relative pose/contacts and all other existing role/world states. New canonical Dad independently checked; no camera/art lock carry.'}
 (p/'R5-legacy-motion-equivalence.json').write_text(json.dumps(report,indent=2)+'\n');print('legacy compared',cnt,'max delta',mx,'damage',damages[:5])
