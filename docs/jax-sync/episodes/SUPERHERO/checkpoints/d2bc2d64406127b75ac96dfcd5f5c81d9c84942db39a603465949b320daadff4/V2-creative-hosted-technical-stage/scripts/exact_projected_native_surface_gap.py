"""Exact minimum vertical gap of evaluated triangle surfaces with shared XY footprint.
Uses affine plane difference extrema at clipped convex polygon vertices, not ray grid min only.
Input triangles in world xyz, named source polygons supplied by actual Blender mesh.
"""
import math
EPS=1e-12
def cross(a,b,c):return (float(b[0])-float(a[0]))*(float(c[1])-float(a[1]))-(float(b[1])-float(a[1]))*(float(c[0])-float(a[0]))
def oriented_xy(t):
 a=[(float(v[0]),float(v[1])) for v in t];q=cross(*a)
 return [] if abs(q)<EPS else a if q>0 else [a[0],a[2],a[1]]
def plane(t,x,y):
 (a,b,c)=t;den=cross(a,b,c);w1=cross(a,(x,y),c)/den;w2=cross(a,b,(x,y))/den
 return float(a[2])+w1*(float(b[2])-float(a[2]))+w2*(float(c[2])-float(a[2]))
def clip(poly,a,b):
 if not poly:return []
 out=[];prev=poly[-1];cp=cross(a,b,prev)
 for cur in poly:
  cc=cross(a,b,cur);i=cc>=-EPS;j=cp>=-EPS
  if i!=j:
   denom=cp-cc
   if abs(denom)>EPS:
    t=max(0.,min(1.,cp/denom));out.append((prev[0]+(cur[0]-prev[0])*t,prev[1]+(cur[1]-prev[1])*t))
  if i:out.append(cur)
  prev,cp=cur,cc
 return out
def bounds(t):return (min(v[0] for v in t),min(v[1] for v in t),max(v[0] for v in t),max(v[1] for v in t))
def exact_gap(cash,hand):
 """Named upper/lower triangles actual projected overlap. Any pair gives lower envelope vs upper envelope min; return witnessed min and count."""
 ca=[(n,t,oriented_xy(t),bounds(t)) for n,t in cash];ha=[(n,t,oriented_xy(t),bounds(t)) for n,t in hand];best=None;count=0
 for cn,c,cp,cb in ca:
  if not cp:continue
  for hn,h,hp,hb in ha:
   if not hp or cb[0]>hb[2]+EPS or hb[0]>cb[2]+EPS or cb[1]>hb[3]+EPS or hb[1]>cb[3]+EPS:continue
   inter=cp[:]
   for i in range(3):
    inter=clip(inter,hp[i],hp[(i+1)%3]);
    if not inter:break
   if not inter:continue
   count+=1
   for x,y in inter:
    cz=plane(c,x,y);hz=plane(h,x,y);g=cz-hz
    if best is None or g<best['actual_min_gap']:
     best={'actual_min_gap':g,'actual_xy':(x,y),'actual_cash_surface_z':cz,'actual_palm_surface_z':hz,'actual_cash_polygon_triangle':cn,'actual_hand_polygon_triangle':hn}
 return {'actual_min_vertical_surface_witness':best,'actual_projected_triangle_pair_count':count}
if __name__=='__main__':
 c=[('c',[(0,0,2),(2,0,3),(0,2,2)])];h=[('h',[(.1,.1,1),(1,.1,1),(.1,1,1)])];g=exact_gap(c,h);assert abs(g['actual_min_vertical_surface_witness']['actual_min_gap']-1.05)<1e-9,g
 assert exact_gap(c,[('away',[(3,3,1),(4,3,1),(3,4,1)])])['actual_min_vertical_surface_witness'] is None
 h2=[('edge',[(-.1,.5,1),(.5,-.1,1),(.9,.9,1)])];assert abs(exact_gap(c,h2)['actual_min_vertical_surface_witness']['actual_min_gap']-1.)<1e-9
 print('3/3 synthetic projected triangle exact gap tests PASS; no actual source/native claim')
