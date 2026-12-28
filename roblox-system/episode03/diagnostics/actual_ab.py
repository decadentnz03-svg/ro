"""Đối chứng EEVEE: đổi trực tiếp node Base Color, giữ alpha. Không dựa vào material_override."""
import sys,json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent.parent/'golden';sys.path.insert(0,str(H))
import bpy,render
def main():
 variant,dest=sys.argv[sys.argv.index('--')+1:];dest=Path(dest);dest.mkdir(exist_ok=True,parents=True);s,q=render.setup(variant)
 if variant=='clay':
  s.view_layers[0].material_override=None
  count=0
  for m in bpy.data.materials:
   if not m.use_nodes:continue
   for p in m.node_tree.nodes:
    if p.type!='BSDF_PRINCIPLED':continue
    # Giữ nguyên alpha và texture cutout tán; chỉ trung hòa màu.
    for link in list(p.inputs['Base Color'].links):m.node_tree.links.remove(link)
    p.inputs['Base Color'].default_value=(.46,.45,.43,1)
    if 'Emission Strength' in p.inputs:p.inputs['Emission Strength'].default_value=0
    count+=1
  q['clay_shader_slots_actually_edited']=count;assert count>10
 f=dest/(variant+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True);q['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();(dest/(variant+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=2));print('VERIFIED_VARIANT',variant)
if __name__=='__main__':main()
