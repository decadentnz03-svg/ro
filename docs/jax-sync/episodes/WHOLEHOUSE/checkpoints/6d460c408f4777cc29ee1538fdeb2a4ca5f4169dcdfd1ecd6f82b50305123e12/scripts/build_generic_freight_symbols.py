"""Regenerate the producer's original authored generic handling pictograms from simple vector primitives only.
No reference video/frame, downloaded image, copied symbol texture, base64 or source pixels.
"""
from pathlib import Path
import argparse,hashlib
from PIL import Image,ImageDraw
PNG_SHA='9b927e49dbd6eadc6851446576b14f0d73efc50511308fb5a505bdd48fd58e29'
RGBA_SHA='6d7ff88899c58c320bc4f781033a6d80e372e107c118288178622d298ba6ad30'
def build():
    image=Image.new('RGBA',(256,256));d=ImageDraw.Draw(image);ink=(4,4,3,255)
    for x,y in [(6,6),(130,6),(6,130),(130,130)]:
        d.rectangle((x,y,x+118,y+118),outline=ink,width=7)
    for x in [34,85]:
        d.polygon([(x,26),(x-20,57),(x+20,57)],fill=ink)
        d.rectangle((x-7,55,x+6,108),fill=ink)
    # Generic fragile glass.
    d.polygon([(153,28),(225,28),(218,61),(194,82),(183,82),(163,61)],fill=ink)
    d.rectangle((183,81,194,109),fill=ink);d.rectangle((164,109,214,118),fill=ink)
    # Generic keep-dry umbrella and hook.
    d.pieslice((20,143,113,222),180,360,fill=ink)
    d.line([(65,181),(65,230),(78,238)],fill=ink,width=9)
    d.rectangle((18,245,115,249),fill=ink)
    # Generic stack/grid symbol.
    d.rectangle((156,153,224,218),outline=ink,width=10)
    d.rectangle((187,161,194,210),fill=ink);d.rectangle((164,174,216,181),fill=ink)
    assert hashlib.sha256(image.tobytes()).hexdigest()==RGBA_SHA
    return image
def sha(p):return hashlib.file_digest(open(p,'rb'),'sha256').hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);a=ap.parse_args()
    assert not a.output.exists();a.output.parent.mkdir(parents=True,exist_ok=True)
    build().save(a.output,format='PNG')
    with Image.open(a.output) as im:
        assert im.mode=='RGBA' and im.size==(256,256) and hashlib.sha256(im.tobytes()).hexdigest()==RGBA_SHA
    assert a.output.stat().st_size==1735 and sha(a.output)==PNG_SHA,(sha(a.output),'unexpected Pillow encoder')
    print('ACTUAL PROCEDURAL CARTON ICON DEPENDENCY VERIFIED',sha(a.output),RGBA_SHA,flush=True)
if __name__=='__main__':main()
