"""Fit native camera to source actor/prop 2D silhouette landmarks, no render or output flip. Source exact ordinals in manual annotations."""
import json,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
p=Path(__file__).resolve().parent
rows=json.loads((p/'R13-camera-worldpoints.json').read_text())
# normalized [left, top, right, bottom] source direct frame silhouettes. Partial occlusions marked in comment; actor visible always weighted strongest.
T={
0:([.14,.16,.57,.73],[.48,.24,.89,.67]),
12:([.13,.15,.55,.76],[.45,.22,.81,.69]),
24:([.07,.12,.61,.78],[.50,.21,.89,.74]),
25:([.16,.25,.60,.91],[.44,.28,.77,.78]),
36:([.16,.25,.60,.91],[.44,.28,.77,.78]),
37:([.08,.21,.72,.89],[.49,.15,.99,.66]),
45:([.07,.20,.80,.88],[.50,.12,1.0,.69]),
52:([.01,.19,.99,.86],[.50,.12,1.0,.71]),
53:([.48,.17,.86,.76],[.20,.47,.49,.51]),
68:([.48,.18,.86,.76],[.20,.47,.49,.51]),
83:([.47,.10,.90,.74],[.20,.47,.49,.51]),
84:([.02,.22,.82,.85],[.02,.06,.67,.37]),
100:([.18,.21,.82,.84],[.44,.08,.72,.25]),
117:([.06,.27,.74,.61],[.42,.08,.76,.25]),
}
def unit(x):return x/max(np.linalg.norm(x),1e-6)
def boxes(a,z):
 loc=z[:3];f=unit(z[3:6]);right=unit(np.cross(f,[0,0,1.]));up=np.cross(right,f)
 xyz=a-loc;d=xyz@f
 if min(d)<.10:return np.array([10,10,10,10])
 x=.5+(xyz@right)/d*z[6]/36
 y=.5-(xyz@up)/d*z[6]/36*.5625
 return np.array([min(x),min(y),max(x),max(y)])
out=[]
for r in rows:
 n=r['n'];a=np.asarray(r['actor']);b=np.asarray(r['prop']);t1,t2=map(np.asarray,T[n]);base=np.array([*r['loc'],*r['forward'],r['lens']]);target=np.asarray(r['loc']) # prior source-driven side, preserve native orientation.
 # Limit offset and direction vs physically authorized source view; no rear/opposite angle trick.
 lo=base-np.array([1.7,2.3,1.5,.38,.38,.30,12.]);hi=base+np.array([1.7,2.3,1.5,.38,.38,.30,12.]);lo[6]=max(26,lo[6]);hi[6]=min(55,hi[6])
 def fun(z):
  aa=boxes(a,z);bb=boxes(b,z);reg=(z-base)/np.array([2.5,3,2.5,.7,.7,.55,20.])
  # Actor silhouette and primary prop. Prop exact projected edges lower weight due source foreground/crop.
  return np.r_[(aa-t1)*2.4,(bb-t2)*(.55 if n<84 else .8),reg*.10,(np.linalg.norm(z[3:6])-1)*.3]
 opt=least_squares(fun,base,bounds=(lo,hi),max_nfev=60,diff_step=1e-4)
 q=opt.x;pre=np.linalg.norm(fun(base));post=np.linalg.norm(fun(q))
 out.append({'n':n,'source_ordinal':2*n,'source_pts':512*n,'camera':r['camera'],'source_actor_bbox':t1.tolist(),'source_prop_bbox':t2.tolist(),'before_actor_bbox':boxes(a,base).tolist(),'before_prop_bbox':boxes(b,base).tolist(),'after_actor_bbox':boxes(a,q).tolist(),'after_prop_bbox':boxes(b,q).tolist(),'weighted_before':pre,'weighted_after':post,'loc':q[:3].tolist(),'forward':unit(q[3:6]).tolist(),'lens':float(q[6])})
 print(n,round(pre,3),round(post,3),np.round(q[:3],2),np.round(q[3:6],2),round(q[6],1))
(p/'R13-source-camera-fit.json').write_text(json.dumps({'source_sha256':'a9513999bad24335b1f974724e890994ce5ae5c1c7d3d234d8b86d756f27cef2','scope':'exact source silhouettes normalized manual bounds at 14 direct decoded anchors; actual Blender actor and props geometry; no reconstructed initial camera claim; R12 n118–148 original accepted path preserved. Actual source video frame-level QA before final.','rows':out},indent=2))
