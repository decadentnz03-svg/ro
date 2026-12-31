import json,hashlib,cv2,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent; P=json.load(open(O/'recovered-source-S001-ground-camera-sole-trajectories.json')); assert P['actual_source_sha256']==hashlib.file_digest(open(R/'source/WHOLEHOUSE.mp4','rb'),'sha256').hexdigest()
# These are visible source silhouette screen-side proxies only. Exclude green ground shadows using neutral near-black RGB; no claim native anatomical joint or true world pose from occluded source pixels.
rows=[]; anchors=[]
for n,h in enumerate(P['actual_source_ground_homographies']):
 now=Image.open(R/f'source/context-native-1080/f{n:04d}.png').convert('RGB').resize((540,960),Image.Resampling.LANCZOS);a=np.array(now);hi=a.max(2);lo=a.min(2);mask=((hi<24)&((hi-lo)<9)).astype('uint8');H=np.asarray(h['source_static_grass_H_f0_to_current_halfres']);inv=np.linalg.inv(H)
 roles={};D=ImageDraw.Draw(now)
 for actor,(x0,y0,x1,y1) in {'Dad':(0,555,268,760),'Jax':(340,555,540,780)}.items():
  # Manually source-viewed anchor stable f0 positions choose a separation line only, not reported sole coordinates. Actual source black lower pixels determine each visible measurement. For merged child explicitly unresolved until distinct lower silhouette gap.
  ranges={'Dad':([0,20,46,65], [56,64.5,75.1,78.2],[92,94.3,93.4,104.8], [323.5,335.2,348.1,352.6],[331,335.1,333.7,347.6]),'Jax':([0,45,65],[208.25,235.2,235.2],[228.5,257.9,266.4],[317,332.9,335],[319,334,338.7])}
  ts,lx,rx,ly,ry=ranges[actor]; ml=[];centers=[]
  for xs,ys in ((lx,ly),(rx,ry)):
   q=H@np.array([2*np.interp(n,ts,xs),2*np.interp(n,ts,ys),1.]);centers.append((q[0]/q[2],q[1]/q[2]))
  split=(centers[0][0]+centers[1][0])/2
  for j,(cx,cy) in enumerate(centers):
   xa=max(x0,int(cx-29),int(split)+1 if j else x0);xb=min(x1,int(cx+30),int(split) if not j else x1);ya=max(y0,int(cy-26));yb=min(y1,int(cy+22)); cut=mask[ya:yb,xa:xb]; count,L,st,_=cv2.connectedComponentsWithStats(cut,8);
   if count<2:continue
   biggest=1+int(np.argmax(st[1:,4]));yy,xx=np.where(L==biggest);
   if len(yy)<40:continue
   ymax=yy.max(); keep=yy>=ymax-3; xx=xx[keep]; yy=yy[keep]; X=float(np.median(xx)+xa);Y=float(np.median(yy)+ya)
   # Child overlapping/cropped silhouettes are distinct local visible extremities only, not separate entire feet when joined.
   if X>537:continue
   z=inv@np.array([X,Y,1.]);ml.append({'x':X,'y':Y,'stable_f0_halfpx':[float(q) for q in z[:2]/z[2]],'source_lower_pixels':int(keep.sum()),'source_screen_side':'left' if j==0 else 'right','actual_mask_roi':[xa,ya,xb,yb]})
  comps=ml;roles[actor]={'visible_components':comps,'source_visibility':'Source Dad visually separated lower shoe tips; measurements actual visible extreme points only' if actor=='Dad' else ('Source child partially overlapping/cropped in middle; local visible silhouette extremity only; separate hidden foot identity/pose unknown' if 5<=n<=39 else 'Source child visible tips; far right may crop, no hidden inference')}
  for j,c in enumerate(comps):
   x,y=c['x'],c['y'];D.ellipse((x-4,y-4,x+4,y+4),outline=(255,70,55) if actor=='Dad' else (250,220,20),width=2);D.text((x-12,y+6),str(j+1),fill=(255,250,250))
 rows.append({'ordinal':n,'source_pts':h['source_pts'],'roles':roles})
 if n in [0,5,10,20,25,30,40,46,55,65]:anchors.append((n,now.crop((0,520,540,800))))
out=Image.new('RGB',(540*2,300*5),(28,28,28));d=ImageDraw.Draw(out)
for j,(n,img) in enumerate(anchors):x=j%2*540;y=j//2*300;out.paste(img,(x,y+20));d.text((x+5,y+3),f'ORIGINAL SOURCE f{n:04d}, red Dad, yellow Jax',fill=(245,245,245))
out.save(O/'recovered-source-visible-neutral-black-shoe-side-tracks-board.jpg',quality=93)
doc={'actual_source_sha256':P['actual_source_sha256'],'method':'Source native decoded frame neutral-black lower visible silhouette segmentation on source ROI, grass source ground H independent; green-shadow rejection; source screen sides, not anatomical identity/occluded guess. Review board for component ambiguity; use actual stance/swing phase manually from decoded source.','rows':rows,'source_ground_homography_sha256':hashlib.file_digest(open(O/'recovered-source-S001-ground-camera-sole-trajectories.json','rb'),'sha256').hexdigest()};(O/'recovered-source-visible-neutral-black-shoe-side-tracks.json').write_text(json.dumps(doc,indent=2))
for r in rows:
 if r['ordinal'] in [0,10,20,25,30,40,46,55,65]:print(r['ordinal'],[(k,[(round(c['x']/2,1),round(c['y']/2,1),[round(q/2,1) for q in c['stable_f0_halfpx']]) for c in v['visible_components']]) for k,v in r['roles'].items()])
