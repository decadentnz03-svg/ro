"""Actual source-only recovered static-ground verified optical flow; source dark lower component and pink FX evidence. No native production."""
from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw
from scipy.ndimage import label,distance_transform_edt,maximum_filter
import json,hashlib
R=Path(__file__).resolve().parents[2];P=Path(__file__).parent;D=R/'source/context-native-1080';imgs=[np.array(Image.open(D/f'f{i:04d}.png').convert('RGB').resize((540,960),Image.Resampling.LANCZOS)) for i in range(66)];gs=[cv2.cvtColor(x,cv2.COLOR_RGB2GRAY) for x in imgs];g0=gs[0];a=imgs[0].astype(np.int16);Y,X=np.mgrid[0:960,0:540];area=(a[:,:,1]>a[:,:,0]+12)&(a[:,:,1]>a[:,:,2]+12)&(a[:,:,1]>55)&(Y>545)&(Y<758)&(X>12)&(X<527);mask=cv2.erode((area.astype('uint8')*255),np.ones((9,9),np.uint8));orig=cv2.goodFeaturesToTrack(g0,maxCorners=420,qualityLevel=.002,minDistance=7,mask=mask,blockSize=7).reshape(-1,2);assert len(orig)>=60,len(orig);cur=orig.copy()
def apply(H,p):
 q=np.c_[p,np.ones(len(p))]@H.T;return q[:,:2]/q[:,2:]
tracks=[];H=np.eye(3);origin0=orig.copy()
def grassy(im):
 a=im.astype(np.int16);m=(a[:,:,1]>a[:,:,0]+9)&(a[:,:,1]>a[:,:,2]+10)&(a[:,:,1]>48)&(Y>545)&(Y<765)&(X>9)&(X<530);return cv2.erode(m.astype('uint8')*255,np.ones((7,7),np.uint8))
for n,g in enumerate(gs):
 if n==0:aa=origin0.copy();bb=aa.copy();err=np.zeros(len(aa));direct=0;adjacent=len(aa)
 else:
  oldH=H.copy();pp=cv2.goodFeaturesToTrack(gs[n-1],maxCorners=420,qualityLevel=.002,minDistance=7,mask=grassy(imgs[n-1]),blockSize=7).reshape(-1,2).astype('float32')
  nq,st,er=cv2.calcOpticalFlowPyrLK(gs[n-1],g,pp.reshape(-1,1,2),None,winSize=(23,23),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,40,.015));bk,st2,e2=cv2.calcOpticalFlowPyrLK(g,gs[n-1],nq,None,winSize=(23,23),maxLevel=3,criteria=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,40,.015));nq=nq.reshape(-1,2);bk=bk.reshape(-1,2);ok=(st.ravel()>0)&(st2.ravel()>0)&(np.linalg.norm(bk-pp,axis=1)<1.55)&(nq[:,0]>8)&(nq[:,0]<532)&(nq[:,1]>500)&(nq[:,1]<790);pp=pp[ok];nq=nq[ok];hs,inl=cv2.findHomography(pp,nq,cv2.RANSAC,1.7,maxIters=2000,confidence=.997);assert hs is not None;ok=inl.ravel().astype(bool);pp=pp[ok];nq=nq[ok];adjacent=len(pp);assert adjacent>=30,(n,adjacent);hs,_=cv2.findHomography(pp,nq,0);H=hs@oldH;aa=apply(np.linalg.inv(oldH),pp);bb=nq;direct=0
  # Re-anchor actual original patches in current source rectified by actual adjacent homography; eliminates local chain drift when source grass remains visible.
  rect=cv2.warpPerspective(g,np.linalg.inv(H),(540,960));A=[];B=[]
  for x,y in origin0.astype(int):
   if x<20 or x>519 or y<20 or y>939:continue
   t=g0[y-5:y+6,x-5:x+6];search=rect[y-16:y+17,x-16:x+17];res=cv2.matchTemplate(search,t,cv2.TM_CCOEFF_NORMED);_,mx,_,loc=cv2.minMaxLoc(res)
   if mx>.69:A.append((x,y));B.append((x-11+loc[0],y-11+loc[1]))
  if len(A)>25:
   A=np.asarray(A,float);B=np.asarray(B,float);cor,ok=cv2.findHomography(A,B,cv2.RANSAC,1.6,maxIters=1000,confidence=.995)
   if cor is not None and ok.sum()>25:
    ok=ok.ravel().astype(bool);direct=int(ok.sum());cor,_=cv2.findHomography(A[ok],B[ok],0);H=H@cor;aa=A[ok];bb=apply(hs@oldH,B[ok])
  err=np.linalg.norm(apply(H,aa)-bb,axis=1)
 rr={'ordinal':n,'source_pts':n*256,'source_static_grass_H_f0_to_current_halfres':(H/H[2,2]).tolist(),'tracked':len(aa),'inliers':len(aa),'median_residual_halfpx':float(np.median(err)),'adjacent_actual_flow_inliers':adjacent,'direct_original_source_patch_anchors':direct,'inlier_initial_points_halfres':aa.tolist(),'inlier_current_points_halfres':bb.tolist()};tracks.append(rr)
 if n%15==0:print('Actual source tracked lawn adjacent + direct re-anchor',n,adjacent,direct,rr['median_residual_halfpx'],flush=True)
# Actual source visibly separate dark lower sole bands; source SCREEN identity only.
feet=[];jfeet=[]
for n,img in enumerate(imgs):
 rgb=img.astype(np.int16);dark=(rgb.max(2)<58)&((rgb.max(2)-rgb.min(2))<26);roi=dark[600:746,:275];yy,xx=np.nonzero(roi);mid=(np.percentile(xx,5)+np.percentile(xx,95))/2;H=np.array(tracks[n]['source_static_grass_H_f0_to_current_halfres']);inv=np.linalg.inv(H);df=[]
 for side,mask in [('left',xx<mid),('right',xx>=mid)]:
  x=xx[mask];y=yy[mask]+600
  if len(x)<12:continue
  top=np.percentile(y,98.5);q=y>=top-7;px=float(np.median(x[q]));py=float(np.percentile(y[q],90));orig=apply(inv,np.array([[px,py]]))[0]/2;df.append({'screen_side':side,'source_screen_sole_halfres':[px,py],'source_screen_sole_reduced':[px/2,py/2],'source_ground_stabilized_f0_reduced':orig.tolist(),'native_anatomical_identity_not_inferred':True,'actual_lower_dark_pixels':int(q.sum())})
 jr=dark[595:765,350:540];lab,count=label(jr);jf=[]
 for k in range(1,count+1):
  yy,xx=np.nonzero(lab==k)
  if len(xx)<85 or (xx.max()-xx.min())<7 or yy.max()<25:continue
  yb=np.percentile(yy,98);q=yy>=yb-8;px=float(np.median(xx[q])+350);py=float(np.percentile(yy[q],90)+595);orig=apply(inv,np.array([[px,py]]))[0]/2;jf.append({'area_halfres':int(len(xx)),'sole_source_halfres':[px,py],'sole_source_reduced':[px/2,py/2],'source_ground_stabilized_f0_reduced':orig.tolist(),'cropped_right_edge_actual':bool(xx.max()>186),'bbox_halfres':[int(xx.min()+350),int(yy.min()+595),int(xx.max()+350),int(yy.max()+595)]})
 jf=sorted(jf,key=lambda q:q['area_halfres'],reverse=True)[:2];jf.sort(key=lambda q:q['sole_source_halfres'][0]);jfeet.append({'ordinal':n,'source_pts':n*256,'visible_actual_dark_lower_sole_components':jf,'source_uncertainty':'Only source screen-separated visible dark lower components; merge/crop/occluded sole identity not inferred.'});feet.append({'ordinal':n,'source_pts':n*256,'actual_source_Dad_two_screen_sole_proxies':df,'actual_source_Jax_visible_lower_contact_proxy':jf})
# Source actual pink heart visible tracks from source f66..134; overlapping effects may partially occlude, detect visible component centers. Original source exact trajectories not invented.
hearts=[]
for n in range(66,135):
 a=np.array(Image.open(D/f'f{n:04d}.png').convert('RGB').resize((270,480),Image.Resampling.LANCZOS)).astype(np.int16);m=(a[:,:,0]>120)&(a[:,:,0]-a[:,:,1]>65)&(a[:,:,2]>40)&(a[:,:,2]>a[:,:,1]*.8)&(a[:,:,1]<105);m[265:,:]=False;lab,c=label(m);rows=[]
 for k in range(1,c+1):
  y,x=np.nonzero(lab==k)
  if len(x)<13:continue
  mask=lab==k;dt=distance_transform_edt(mask);ps=np.argwhere((dt==maximum_filter(dt,9))&(dt>2.2));ps=sorted(ps,key=lambda p:dt[p[0],p[1]],reverse=True);chosen=[]
  for yy,xx in ps:
   if any((yy-y0)**2+(xx-x0)**2<max(8,1.4*dt[yy,xx])**2 for y0,x0 in chosen):continue
   if dt[yy,xx]<max(2.3,dt.max()*.45):continue
   chosen.append((yy,xx))
  if not chosen:chosen=[(int(np.median(y)),int(np.median(x)))];
  for yy,xx in chosen:
   hsize=max(6.5,min(34,float(dt[yy,xx]*2.65)));rows.append({'actual_visible_center_reduced':[float(xx),float(yy)],'nominal_width_reduced':hsize,'source_component_area':int(len(x)),'source_overlapping_cluster':len(chosen)>1})
 hearts.append({'ordinal':n,'source_pts':n*256,'actual_visible_source_pink_heart_estimates':rows})
obj={'actual_source_sha256':__import__('os').environ['AUTHORIZED_SOURCE_SHA256'],'method':'Original recovered source native bytes only; OpenCV actual source adjacent forward/backward pyramidal optical flow, RANSAC and direct original rectified patch re-anchors, source dark lower visible screen sole proxies and pink component source VFX. No future native production or exact concealed joint inference.','actual_source_ground_homographies':tracks,'actual_source_sole_stabilized_trajectories':feet};(P/'recovered-source-S001-ground-camera-sole-trajectories.json').write_text(json.dumps(obj,indent=2));(P/'recovered-source-Jax-visible-two-sole-trajectory.json').write_text(json.dumps({'method':'Actual source visible components only, no hidden anatomical inference','rows':jfeet},indent=2));(P/'recovered-source-S002-heart-track-visible.json').write_text(json.dumps({'method':'Actual source color visible pink heart components/distance-field peaks, overlapping uncertain; producer native source anchor visual compare still required.','rows':hearts},indent=2))
# Actual source crops with projected ground feature evidence, source left/right sole markers no source output substitution.
ns=[0,10,20,28,40,46,55,65];w,h=270,480;im=Image.new('RGB',(4*w,2*(h+20)),(20,25,30));d=ImageDraw.Draw(im)
for i,n in enumerate(ns):
 x=i%4*w;y=i//4*(h+20);base=Image.fromarray(imgs[n]).resize((w,h),Image.Resampling.LANCZOS);dr=ImageDraw.Draw(base);q=tracks[n]
 for a in q['inlier_current_points_halfres'][::6]:xx,yy=np.array(a)/2;dr.ellipse((xx-1,yy-1,xx+1,yy+1),fill='cyan')
 for a in feet[n]['actual_source_Dad_two_screen_sole_proxies']:
  xx,yy=a['source_screen_sole_reduced'];dr.ellipse((xx-3,yy-3,xx+3,yy+3),outline='red',width=2)
 for a in jfeet[n]['visible_actual_dark_lower_sole_components']:
  xx,yy=a['sole_source_reduced'];dr.ellipse((xx-3,yy-3,xx+3,yy+3),outline='yellow',width=2)
 im.paste(base,(x,y+20));d.text((x+5,y+3),f'SOURCE f{n:02} actual features / visible sole proxy',fill='white')
im.save(P/'recovered-source-ground-feet-visible-proof.jpg',quality=93)
print('Actual source motion tracking worst H residual',max(x['median_residual_halfpx'] for x in tracks),'min inliers',min(x['inliers'] for x in tracks),'source feet/heart tracks all source ordinals',flush=True)
