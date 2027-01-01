import sys
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.append(str(Path(__file__).resolve().parent.parent/'Fit'))
from tailor import *
from mathutils.bvhtree import BVHTree
q=make()
p=q[953];f=F[953];coat=BVHTree.FromPolygons(q[940].tolist(),F[940].tolist(),all_triangles=True)
def check(points):
 t=BVHTree.FromPolygons(points.tolist(),f.tolist(),all_triangles=True)
 print("coat overlap",len(t.overlap(coat)))
 for i,(a,b) in enumerate([(0,4934),(4934,5093),(5093,5295),(5295,5440)]):
  x=points[a:b]
  for r,s in ([(1040,1060),(1060,1080),(1080,1100),(1100,1130)] if i==0 else [(920,1210)]):
   y=x[(x[:,1]>-35)&(x[:,2]>=r)&(x[:,2]<s)]
   j=[coat.find_nearest(v.tolist())for v in y];d=np.array([v[3] for v in j]);ind=d.argmin()
   print(i,r,len(y),np.percentile(d,[0,50,100]).round(2),y[ind].round(1),(np.array(j[ind][0])-y[ind]).round(2))
if True:
 # Tailored tuck on waist chain. Re-seat the two independent belt eyelets against the coat.
 x,y,z=q[953].T
 idx=np.arange(len(x))
 lift=(4.25*sm(z,1049,1072)+3.95*sm(z,1070,1090)+10.85*sm(z,1086,1112))*sm(y,-36,5)
 x[idx<4934]+=lift[idx<4934]
 y[:4934]+=9.95*sm(z[:4934],1078,1104)*sm(y[:4934],-6,14)
 x[4934:5093]+=5.05
 x[5295:5440]+=5.50
check(p)
t=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
from collections import Counter
ix=np.searchsorted([4934,5093,5295],f[:,0],side='right')
print(Counter((int(ix[a]),int(ix[b]))for a,b in t.overlap(t) if a<b and np.min(np.linalg.norm(p[f[a]][:,None]-p[f[b]][None,:],axis=2))>.002))

