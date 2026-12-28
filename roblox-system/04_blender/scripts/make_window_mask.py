"""Original recolor mask for licensed Brick Shop texture; only glass panes, not source photo/clip."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[2];d=ROOT/'04_blender/assets/sketchfab/548d4a0e62b54efcab4483fb6d0c3611'
src=next(d.rglob('storefront_1_baseColor.png'))
W,H=Image.open(src).size
mask=Image.new('L',(1024,1024));draw=ImageDraw.Draw(mask)
# Regions derived from the licensed atlas itself; preserve existing trim and sash.
for x0,x1 in [(169,225),(239,296),(438,493),(512,567),(721,778),(790,853)]:
 for y0,y1 in [(619,688),(703,767)]:draw.rectangle((x0,y0,x1,y1),fill=255)
for x0,x1 in [(91,220),(236,348),(671,793),(810,934)]:
 for y0,y1 in [(222,384),(402,443)]:draw.rectangle((x0,y0,x1,y1),fill=158)
mask=mask.filter(ImageFilter.GaussianBlur(1.2)).resize((W,H))
out=d/'window-emission-mask.png';mask.save(out);print(out.name)
