"""Internal Blender entry point. Normalizes output encoding, not authored animation."""
import bpy, json, os, sys
from pathlib import Path

def native_dependency_paths(b, allowed):
    """Reconcile exact Blender runtime path occurrences; only positively known local packed/history references exempt."""
    import hashlib
    from pathlib import Path
    from collections import Counter
    B=b.data
    all_paths=Counter(Path(p).resolve() for p in b.utils.blend_paths(absolute=True,packed=True))
    unpacked=Counter(Path(p).resolve() for p in b.utils.blend_paths(absolute=True,packed=False))
    historical=Counter();packed=Counter();live=set();details=[]
    def resolve(p,owner=None):
        if not p:return None
        return Path(b.path.abspath(p,library=getattr(owner,'library',None))).resolve()
    for x in B.libraries:live.add(resolve(x.filepath,x))
    for prop in B.bl_rna.properties:
        if prop.type!='COLLECTION':continue
        for x in getattr(B,prop.identifier):
            if not isinstance(x,b.types.ID):continue
            lib=x.library
            if lib is not None:live.add(resolve(lib.filepath,lib))
            w=x.library_weak_reference
            if w is not None and lib is None and not x.is_library_indirect:
                path=resolve(w.filepath,x)
                if path is not None:
                    historical[path]+=1;details.append(['local_historical_append',type(x).__name__,x.name,w.id_name,str(path)])
            fp=getattr(x,'filepath',None)
            if not isinstance(fp,str) or not fp or fp=='<builtin>':continue
            path=resolve(fp,x)
            if isinstance(x,b.types.Image):
                entries=list(x.packed_files)
                if x.source=='FILE' and lib is None and len(entries)==1 and entries[0].packed_file:
                    raw=bytes(entries[0].packed_file.data)
                    if raw and len(x.pixels)>0 and x.has_data and min(x.size)>0:
                        packed[path]+=1;details.append(['packed_static_image',x.name,len(raw),hashlib.sha256(raw).hexdigest(),list(x.size),str(path)])
                        continue
            # Any other ID with a filepath, linked ID, and any unpacked/dynamic file image remain actual dependencies.
            live.add(path)
            details.append(['runtime_dependency',type(x).__name__,x.name,str(path)])
    live.discard(None)
    all_observed=set(all_paths)|set(unpacked)|live|set(historical)|set(packed)
    # If a path carries an unexplained occurrence, demand it as a real locked input.
    # If known exempt counts exceed Blender-reported counts, do not exempt that ambiguous path.
    exempt={p for p in all_observed if p not in live and all_paths[p]>0 and
            all_paths[p]==historical[p]+packed[p] and unpacked[p]==historical[p]}
    required=all_observed-exempt
    for path in required:
        if path not in allowed or not path.is_file():
            raise ValueError("unlocked/unavailable actual external dependency (packed and historical paths are exempt only with exact reconciled provenance)")
    return {'historical_counts':historical,'packed_counts':packed,'live':live,'required':required,'exempt':exempt,
            'all_paths_counts':all_paths,'unpacked_paths_counts':unpacked,'details':details}

args=sys.argv[sys.argv.index("--")+1:]
job= json.loads(Path(args[0]).read_text())
stage=Path(args[1]); groups=json.loads(args[2]); spec=job["spec"]
scene=bpy.context.scene
r=scene.render
root=Path(args[0]).resolve().parent
allowed={(root/name).resolve() for name in job["files"]}
if spec.get("episode") in {"JFCH01","JFCH02","JFCH03","JFCH04"} and spec.get("workflow")=="stylized_stages" and spec.get("audience_locale")=="de-CH" and not spec.get("synthetic_fixture",False):
    native_dependency_paths(bpy,allowed)
else:
    for reference in bpy.utils.blend_paths(absolute=True,packed=True):
        linked=Path(reference).resolve()
        if linked not in allowed or not linked.is_file():
            raise ValueError("unlocked/unavailable unpacked Blender dependency; pack or declare exact relative file")
if (r.engine != spec["engine"] or [r.resolution_x,r.resolution_y]!=spec["resolution"]
    or r.resolution_percentage != 100 or r.fps!=30 or r.fps_base!=1 or scene.camera is None
    or r.use_border or r.use_multiview or r.use_sequencer and scene.sequence_editor is not None and len(scene.sequence_editor.sequences_all)>0):
    raise ValueError("actual loaded engine, clock, resolution, camera or output mode conflicts with lock")
r.image_settings.file_format="PNG"
r.image_settings.color_mode="RGB"
r.image_settings.color_depth="8"
r.image_settings.compression=60
r.use_file_extension=True
for a,b in groups:
    out=stage/f"{a:08d}-{b:08d}"
    out.mkdir()
    for n in range(a,b+1):
        frame=spec["blender_first_frame"]+n-spec["output_ordinals"][0]
        if not scene.frame_start <= frame <= scene.frame_end:
            raise ValueError(f"authored frame absent: {frame}")
        scene.frame_set(frame)
        dst=out/f"render_{n:08d}.png"
        r.filepath=str(dst)
        bpy.ops.render.render(write_still=True)
        if not dst.is_file() or dst.stat().st_size==0:
            raise ValueError(f"render missing: {dst.name}")
        print("V1_ACTUAL_FRAME",n,frame,dst.stat().st_size,flush=True)
