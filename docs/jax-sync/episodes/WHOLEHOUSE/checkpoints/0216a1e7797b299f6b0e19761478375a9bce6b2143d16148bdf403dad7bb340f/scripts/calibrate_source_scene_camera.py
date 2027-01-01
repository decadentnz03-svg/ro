"""Source static landmark compensation and physical target mapping, scene1 real START prerequisite present."""
import json,hashlib,math,numpy as np
from scipy.optimize import least_squares
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent; P=R/'handoff/source-analysis';assert (R/'handoff/WHOLEHOUSE-SCENE01-V1-RECOVERY-BUILD1-actual-start-receipt.json').exists()
G=json.load(open(P/'recovered-source-S001-ground-camera-sole-trajectories.json'))['actual_source_ground_homographies'];F=json.load(open(P/'recovered-source-visible-neutral-black-shoe-side-tracks.json'))['rows']
K=32/36*960; CX=270;CY=480;z0=.171
# Source-established original R4G physical camera anchor, unchanged source-specific lens/f0 pose; new per-frame fitting to actual source static ground landmark H.
seed=np.array([28.9673138,1.15,2.0,math.radians(20),math.radians(-6),0.0]);
def axes(v):
 x,y,z,ya,pi,ro=v;f=np.array([np.sin(ya)*np.cos(pi),np.cos(ya)*np.cos(pi),np.sin(pi)]);right=np.array([np.cos(ya),-np.sin(ya),0]);up=np.cross(right,f);rr=np.cos(ro)*right+np.sin(ro)*up;uu=-np.sin(ro)*right+np.cos(ro)*up;return f,rr,uu

def ray(v,xy,z):
 p=np.array(v[:3]);f,r,u=axes(v);xy=np.array(xy);d=f+(xy[0]-CX)/K*r+(CY-xy[1])/K*u;return p+(z-p[2])/d[2]*d

def project(v,w):
 f,r,u=axes(v);q=w-np.array(v[:3]);d=q@f;return np.column_stack((CX+K*(q@r)/d,CY-K*(q@u)/d))
rows=[];prev=seed
for h in G:
 i=h['ordinal'];xy=np.asarray(h['inlier_initial_points_halfres'],dtype=float); xy=xy[(xy[:,1]>605)&(xy[:,1]<775)]
 # Stable source ground only from actual tracked H; ray plane calibration excludes pixels outside source ground ROI.
 w=np.asarray([ray(seed,p,z0) for p in xy]);H=np.asarray(h['source_static_grass_H_f0_to_current_halfres']);q=np.column_stack((xy,np.ones(len(xy))))@H.T;target=q[:,:2]/q[:,2:3]
 if i:
  r=least_squares(lambda v:(project(v,w)-target).ravel(),prev,bounds=([20,-6,.75,-.5,-.65,-.25],[44,14,5,1.0,.30,.25]),loss='soft_l1',f_scale=1,max_nfev=90);v=r.x
 else:v=seed.copy()
 f,right,up=axes(v);e=np.linalg.norm(project(v,w)-target,axis=1);rows.append({'ordinal':i,'source_pts':i*256,'location':v[:3].tolist(),'forward':f.tolist(),'right':right.tolist(),'up':up.tolist(),'lens':32,'sensor_fit':'VERTICAL','source_ground_reprojection_median_halfpx':float(np.median(e)),'source_ground_reprojection_p95_halfpx':float(np.percentile(e,95))});prev=v
# Source screen left/right sole component true visible extreme at known contact phase. Source camera compensation is separate; physical stance anchors are fixed world coordinates, not tracking these screen values each frame.
def srcpoint(n,actor,side,z):
 rr=next(q for q in F[n]['roles'][actor]['visible_components'] if q['source_screen_side']==side);return ray(seed,rr['stable_f0_halfpx'],z).tolist()
D={'right_early_plant':srcpoint(0,'Dad','right',z0),'left_initial_visible_swing':srcpoint(0,'Dad','left',z0+.10),'left_forward_plant':srcpoint(46,'Dad','left',z0),'right_late_plant':srcpoint(65,'Dad','right',z0)}
J={'right_early_plant':srcpoint(0,'Jax','right',.294),'left_initial_visible_swing':srcpoint(0,'Jax','left',.294+.055),'left_forward_plant':srcpoint(46,'Jax','left',.294),'right_late_plant':srcpoint(65,'Jax','right',.294)}
for a in (D,J):a['left_initial_visible_swing'][2]=z0 if a is D else .294
result={'source_camera_basis':'Actual original static-grass H fit, source-established prior physical f0 camera anchor independent of native root; screen-side proxy not concealed anatomy','camera_rows':rows,'Dad_world_target_anchors':D,'Jax_world_target_anchors':J,'source_actual_before_render_sha256':hashlib.file_digest(open(R/'handoff/historical-render-before/S001-V1-preview.mp4','rb'),'sha256').hexdigest(),'physical_scope':'Producer source-established visible stance/swing phase: actual native evaluated ground contact after build required. These target rays are physical camera-calibrated scene targets, not source world ground truth or native render proof.'}
(O/'evidence/source-camera-world-fit-and-targets.json').write_text(json.dumps(result,indent=2));print('CAMERA actual source fit median max',max(x['source_ground_reprojection_median_halfpx'] for x in rows));print('world anchors',D,J)
