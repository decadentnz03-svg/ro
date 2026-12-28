"""Pad blank exterior of licensed CC-BY texture atlas so UV seam cannot sample white border."""
from pathlib import Path
from PIL import Image
import numpy as np
ROOT=Path(__file__).resolve().parents[2];d=ROOT/'04_blender/assets/sketchfab/548d4a0e62b54efcab4483fb6d0c3611'
for p in (d/'model').rglob('storefront_1*baseColor.png'):
 im=Image.open(p).convert('RGB');a=np.array(im);nonwhite=np.any(a<235,axis=2);# atlas photo rectangles, preserve pixels within each row/col
 assert nonwhite.any()
 y,x=np.where(nonwhite);x0,x1=int(x.min()),int(x.max());y0,y1=int(y.min()),int(y.max())
 # clamp only surrounding margins. White details inside original rectangle remain unchanged.
 iy=np.clip(np.arange(a.shape[0]),y0,y1);ix=np.clip(np.arange(a.shape[1]),x0,x1)
 padded=a[iy[:,None],ix[None,:]].copy()
 # also remove one-pixel near-white artifact along outer area across mipmaps, not in actual texture.
 out=d/('padded-'+p.name);Image.fromarray(padded).save(out);print(out.name,'rect',x0,y0,x1,y1)
