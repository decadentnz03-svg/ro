from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
O=Path(__file__).parent/'textures'; a=np.array(Image.open(O/'jax-source-black-native-uv.png').convert('RGBA')); rgb=a[:,:,:3].copy();mask=np.zeros(a.shape[:2],np.uint8)
# Front face existing UV island x64..319 / y128..383, atlas clothing upright on rotated x axis. Remove two legacy drawstrings only, retain cloth folds.
region=rgb[210:292,200:302]; m=(region.max(2)>90)&(region.min(2)>70);mask[210:292,200:302]=m.astype('uint8')*255;mask=cv2.dilate(mask,np.ones((5,5),np.uint8));rgb=cv2.inpaint(rgb,mask,4,cv2.INPAINT_TELEA);a[:,:,:3]=rgb; im=Image.fromarray(a);d=ImageDraw.Draw(im)
# True existing front texture center zipper, narrow pale centered track and puller; not face, geometry or new control.
d.line([(70,255),(313,255)],fill=(65,67,70,255),width=8);d.line([(72,255),(313,255)],fill=(203,210,210,255),width=3);d.rounded_rectangle((296,251,313,258),radius=2,fill=(207,213,213,255));im.save(O/'jax-source-black-native-uv-zipper.png')
# Source f253 actual existing native torso shirt four-line textual print.
old=Image.open(O/'brother-source-native-torso-print.png').convert('RGB');a=np.array(old);rng=np.random.default_rng(2026);noise=rng.normal(0,1.6,(512,512));base=np.clip(np.array([17,18,20])[None,None,:]+noise[:,:,None],9,27).astype('uint8');im=Image.fromarray(base,'RGB');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',49)
for i,word in enumerate(["don't","make","me","mad"]):
 b=d.textbbox((0,0),word,font=font);d.text(((512-(b[2]-b[0]))/2,70+i*57),word,font=font,fill=(193,197,194))
im.save(O/'brother-source-native-torso-print-fourlines.png')
