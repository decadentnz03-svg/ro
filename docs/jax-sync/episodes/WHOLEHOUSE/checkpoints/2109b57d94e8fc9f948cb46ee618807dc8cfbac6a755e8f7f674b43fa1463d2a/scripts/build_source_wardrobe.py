"""Pure appearance work on native supplied UV/texture material. No body geometry or additional rig."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent/'textures';O.mkdir(exist_ok=True)
# Source Jax black outfit: recolor provided exact Jax native UV atlas with its folds and drawstrings, preserving material layout.
a=np.array(Image.open(R/'repo/assets/cast/jax/body.png').convert('RGBA'));v=a[:,:,:3].astype(float);B= (v[:,:,2]>v[:,:,0]*1.33+8)&(v[:,:,2]>v[:,:,1]*1.12+5);l=v[:,:,0]*.22+v[:,:,1]*.7+v[:,:,2]*.08;g=np.clip(10+l*.135,7,43);v[B]=np.stack((g,g*1.01,g*1.06),axis=-1)[B];skin=(v[:,:,0]>165)&(v[:,:,1]>115)&(v[:,:,0]>v[:,:,2]+32)&(v[:,:,1]>v[:,:,2]+10);v[skin]=np.column_stack((np.clip(v[:,:,0][skin]*.98,0,255),np.clip(v[:,:,1][skin]*1.07,0,255),np.clip(v[:,:,2][skin]*.94,0,255)));a[:,:,:3]=np.uint8(np.clip(v,0,255));Image.fromarray(a).save(O/'jax-source-black-native-uv.png')
# Brother source visible text on original native torso front surface, no new garment geometry.
rng=np.random.default_rng(123);noise=rng.normal(0,1.6,(512,512));base=np.clip(np.array([17,18,20])[None,None,:]+noise[:,:,None],9,27).astype('uint8');im=Image.fromarray(base,'RGB');d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',50)
for i,word in enumerate(["don't","make","me"]):
 b=d.textbbox((0,0),word,font=font);d.text(((512-(b[2]-b[0]))/2,76+i*57),word,font=font,fill=(191,194,191))
im.save(O/'brother-source-native-torso-print.png')
# Source Mom pale blue knit sweater and visible small white collar. Colored textile, 2D print only.
y,x=np.mgrid[0:512,0:512];fib=np.sin(x*1.6)+np.sin(x*.48+y*.13)+rng.normal(0,.9,(512,512));base=np.clip(np.array([124,187,215])[None,None,:]+fib[:,:,None]*6,77,232).astype('uint8');im=Image.fromarray(base,'RGB');d=ImageDraw.Draw(im);d.ellipse((150,-40,264,100),fill='#dbeaf4');d.ellipse((248,-40,362,100),fill='#dbeaf4');d.ellipse((188,-57,325,32),fill='#f3ddc2');im.save(O/'mom-source-native-knit-collar.png')
print('Actual source-specific Wardrobe texture inputs, native UV preserved')
