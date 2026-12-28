"""Kiểm parallax một giây với chính set golden. Không tạo phim tập hoặc chèn ảnh nguồn."""
import sys,os,json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent.parent/'golden';sys.path.insert(0,str(H))
import render
import bpy
from mathutils import Vector
from animation import camera_path
from common import ground
def main():
 a=sys.argv[sys.argv.index('--')+1:];lo,hi=map(int,a[:2]);out=Path(a[2]);out.mkdir(parents=True,exist_ok=True);s,q=render.setup('grade');c=s.camera;s.frame_set(12)
 eye=c.location.copy();rot=c.rotation_euler.to_matrix()@Vector((0,0,-1));target=eye+rot*3.4;c.animation_data_clear();camera_path(c,[(1,eye+Vector((-.18,-.03,0)),target+Vector((-.055,0,0))),(12,eye,target),(24,eye+Vector((.18,.03,0)),target+Vector((.055,0,0)))])
 s.frame_start=lo;s.frame_end=hi;s.render.filepath=str(out/'');s.render.use_file_extension=True;s.render.use_persistent_data=True
 # Ghi trực tiếp frame sequence bằng animation=True để reuse cache thay vì mở lại kernel cho từng ảnh.
 s.render.filepath=str(out/'f_');bpy.ops.render.render(animation=True)
 files=sorted(out.glob('f_*.png'));assert len(files)==hi-lo+1
 q.update(lo=lo,hi=hi,frames={int(f.stem.split('_')[-1]):hashlib.sha256(f.read_bytes()).hexdigest() for f in files});(out/f'check-{lo:02}.json').write_text(json.dumps(q,ensure_ascii=False,indent=2));print('GOLDEN_SEQUENCE_PASS',lo,hi)
if __name__=='__main__':main()
