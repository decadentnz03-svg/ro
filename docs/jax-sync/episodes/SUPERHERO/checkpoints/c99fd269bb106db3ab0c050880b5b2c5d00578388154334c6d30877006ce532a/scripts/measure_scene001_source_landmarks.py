"""PUBLIC DOCS RECOVERY COPY: no original source/native binaries/credentials shipped. Supply authorized inputs locally and use private actual reviews, never substitute these text records for signatures."""
"""Source-only diagnostics, no native animation. 540×960 coordinate measurements, original RGB frames bound by SHA."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
E=Path(__file__).resolve().parents[1]
P=E/'input/scene001-context/exact-native-rgb';OUT=E/'source-spec'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
yy,xx=np.mgrid[:960,:540]
def comp(m,roi,min_area=100):
 a,b,c,d=roi
 lab,n=ndimage.label(m&(xx>=a)&(xx<=c)&(yy>=b)&(yy<=d))
 count=np.bincount(lab.ravel());count[0]=0
 ans=[]
 for k in np.argsort(count)[::-1][:4]:
  if count[k]<min_area:continue
  y,x=np.where(lab==k)
  ans.append({'area':int(count[k]),'bbox':[int(x.min()),int(y.min()),int(x.max()),int(y.max())],'center_xy':[round(float(np.mean(x)),2),round(float(np.mean(y)),2)]})
 return ans
rows=[]
for f in range(102):
 p=P/f'f{f:04}.png'
 a=np.asarray(Image.open(p).convert('RGB').resize((540,960),Image.Resampling.LANCZOS))
 r,g,b=(a[:,:,i].astype(int) for i in range(3))
 dark=(np.max(a,axis=2)<80)&(np.max(a,axis=2)-np.min(a,axis=2)<60)
 yellow=(r>160)&(g>140)&(b<110)&((r+g)//2-b>60)
 skin=(r>180)&(g>145)&(b>90)&(r>b+14)&(r>=g)&(r-g<65)
 sh=next(i for i,(x,y) in enumerate([(0,15),(16,28),(29,53),(54,66),(67,84),(85,101)],1) if x<=f<=y)
 if sh==1:
  ds={'hero_body_dark_candidates':comp(dark,(110,570,430,949)),'hero_hair_candidates':comp(dark,(168,510,370,655),70),'statue_gold_body_candidates':comp(yellow,(65,190,510,544)),'statue_head_gold_candidates':comp(yellow,(180,148,385,280),70),'plaque_gold_candidates':comp(yellow,(10,0,539,140))}
 elif sh==2:
  ds={'portrait_hair_dark_candidates':comp(dark,(45,160,480,470)),'plaque_gold_candidates':comp(yellow,(0,190,539,805)),'portrait_skin_candidates':comp(skin,(85,240,430,560)),'statue_visible_gold_candidates':comp(yellow,(82,730,539,959))}
 elif sh==3:
  ds={'gold_statue_torso_and_upper_candidates':comp(yellow,(0,270,539,670)),'gold_statue_lower_candidates':comp(yellow,(20,620,530,959)),'statue_dark_glasses_candidates':comp(dark,(155,210,380,320)),'portrait_dark_hair_candidates':comp(dark,(125,65,420,210))}
 elif sh==4:
  ds={'hero_body_dark_candidates':comp(dark,(40,460,500,959)),'hero_hair_dark_candidates':comp(dark,(100,200,430,455)),'face_skin_candidates':comp(skin,(160,330,400,500))}
 elif sh==5:
  ds={'hero_body_dark_candidates':comp(dark,(110,510,460,930)),'hero_hair_dark_candidates':comp(dark,(135,350,470,550)),'hero_skin_candidates':comp(skin,(130,400,460,640)),'piano_airborne_dark_candidates':comp(dark,(0,195,539,420)) if f==78 else [],'statue_gold_and_shadow_candidates':comp(yellow,(100,0,539,430))}
 else:
  ds={'hero_body_dark_candidates':comp(dark,(35,325,539,959)),'hero_hair_dark_candidates':comp(dark,(90,70,465,370)),'face_skin_candidates':comp(skin,(150,185,455,460)),'source_left_arm_cash_visible_region_candidates':comp(skin,(0,300,252,760))}
 rows.append(dict(ordinal=f,pts=f*512,shot=sh,source_rgb_frame_sha256=sha(p),diagnostic_candidates=ds))
out=OUT/'SCENE001-recovery-source-landmark-diagnostics.json'
out.write_text(json.dumps(dict(source_sha256='1fb65bca6280e2b672f08f1c8c21cfad56dd462c204f2fa3059e9a435c564133',dimensions_measurement=[540,960],method='Connected-component color candidate boxes in source-only exact decoded RGB downsample; diagnostic, NOT authoritative exact landmarks (confetti, captions and occlusions contaminate masks). Review visually; smooth physical camera target between actual source cuts; no source hidden details inferred.',frames=rows),indent=2))
print('source-only landmark diagnostics',len(rows),sha(out))
