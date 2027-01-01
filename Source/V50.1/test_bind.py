from tailor import *
from readout import *
from geometry import gap,intersections
sys.path.insert(0,str(R.parent/'3D角色网页/轻量预览'))
from review_geometry import pixel
def evaluate(*params):
 patch,P,J,W=create(*params)
 for k,f in [('guide',7),('guide',38),('legacy',749),('overhead',26),('young',10),('soft',50)]:
  r,b=at(k,f);g=anatomy(k,f,r,b)[972];x=lbs(P,J,W,r,b)
  if f==7:
   F=np.vstack([I,extra[972]['faces']+len(xyz)])
   n=np.r_[owner[I[:,0]],np.full(len(extra[972]['faces']),972)]
   print('rays',[[q[:2]for q in h[:3]]for h in pixel(np.r_[x,g[0]],F,n,b,r,180,0,[[310.5,358.5],[544.5,360.5]])])
  print(k,f, end=' ')
  for j,i,h in [(938,151,154),(939,855,858)]:
   sl=sel(j);a=x[sl];t=P[sl]
   E=edges(tris(j));ds=np.load(R/'Rig/ease50.npz')[str(j)+'_mm']
   E=E[ds[E].min(1)<=112];u=length(np.diff(a[E],axis=1)[:,0])/length(np.diff(t[E],axis=1)[:,0])
   q,g0=pairs[owner[pairs[:,0]]==j].T
   z=gap(g[0],x[q]);ix=np.argmin(z[:,0]);self=intersections(j,a,ds<=112)
   print(j,'fix/max/p95',np.round([length(a[i]-a[h])/length(t[i]-t[h]),np.max(u),np.percentile(u,95)],2),'gap',round(z[ix,0],2),q[ix]-sl.start,'self',self[-1],end=' | ')
  print('346/367',gap(g[0],x[sel(943)][[346,367]])[:,0].round(1))
if __name__=='__main__':evaluate(*map(float,sys.argv[1:]))
