"""Lossless RGB packaging of already-generated PNG witnesses, remove all metadata.
Never reads or publishes source imagery as a production input by itself.
"""
from pathlib import Path
import hashlib
from PIL import Image
def sha(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def decoded_rgb(p,width,height,metadata_free=False):
    p=Path(p);need(p.is_file() and not p.is_symlink(),"generated PNG must be regular file")
    with Image.open(p) as im:
        need(im.format=="PNG" and im.mode=="RGB" and im.size==(width,height) and getattr(im,"n_frames",1)==1,"actual generated PNG dimensions/RGB/shape differ")
        need(not metadata_free or not im.info,"packaged PNG metadata not empty")
        return im.tobytes()
def package_generated_png(raw,derived,width,height):
    raw,derived=Path(raw),Path(derived);need(not derived.exists() and raw.resolve()!=derived.resolve(),"fresh distinct metadata-free output required")
    before=sha(raw);rgb=decoded_rgb(raw,width,height);Image.frombytes("RGB",(width,height),rgb).save(derived,format="PNG",compress_level=6)
    copied=decoded_rgb(derived,width,height,True);need(copied==rgb and sha(raw)==before,"source-generated raw bytes or decoded pixel equality changed")
    digest=hashlib.sha256(rgb).hexdigest()
    return {"actual_transient_raw_sha256":before,"actual_raw_decoded_RGB_sha256":digest,
            "actual_metadata_free_packaged_png_sha256":sha(derived),"actual_packaged_decoded_RGB_sha256":hashlib.sha256(copied).hexdigest(),
            "actual_packaged_bytes":derived.stat().st_size,"actual_raw_vs_packaged_RGB_identical":True,"raw_original_file_not_artifact":True}
