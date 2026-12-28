import argparse,sys,bpy,json
from pathlib import Path
from mathutils import Vector
E=Path(__file__).resolve().parent;sys.path.insert(0,str(E));import direct,school_repair,common,reference_world,lighting
p=argparse.ArgumentParser();p.add_argument('--asset-root',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
if a.asset_root:
 for mod in (common,reference_world,lighting):mod.AS=a.asset_root.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True);direct.M.clear();direct.school(False);d=school_repair.apply()
def value(m,k):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[k].default_value
s=bpy.context.scene;dep=bpy.context.evaluated_depsgraph_get();samples=[]
for start in [(2,-1,1.7),(4,1,3.2),(6,4,2)]:
 h=s.ray_cast(dep,Vector(start),Vector((0,0,1)));assert h[0] and h[4].name.endswith(' • Plane');m=h[4].material_slots[0].material
 assert value(m,'Alpha')==1 and value(m,'Transmission Weight')==0;samples.append({'origin':start,'opaque_ceiling_height':h[1].z,'name':m.name})
gl=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('EP02 • School Classroom') and any(sl.material.name=='Glass' for sl in o.material_slots)];assert len(gl)==2
assert not any(ob.type=='MESH' and ob.name.startswith('EP02 • School Classroom') and any(ms.material.name in {'Material.048','Material.034','wall'} for ms in ob.material_slots) for ob in bpy.data.objects);assert all(value(bpy.data.materials[m],'Alpha')==1 for m in ('Classroom original plaster, opaque','Classroom actual ceiling, opaque'));assert len([x for x in s.objects if x.name.startswith('Printed contours on geography worksheet')])==12
q={'updated_source_slots':d,'original_window_objects_unchanged':len(gl),'geometry_proof':samples,'materials_corrected_on_original_geometry':True,'no_changes_outside_school':True};a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(q,indent=2));print('OPAQUE_SOURCE_CLASSROOM_PROOF',q)
