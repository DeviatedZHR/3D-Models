from pathlib import Path
import sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'Engine'))
from skin import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def weld(k):
 p=xyz[sel(k)]*1e3;f=tris(k)
 _,i,m=np.unique(p.round(3),axis=0,return_index=True,return_inverse=True)
 return p[i],m.ravel()[f],ids[sel(k)][i],w[sel(k)][i],i
def comps(n,E):
 g=coo_matrix((np.ones(len(E)),E.T),shape=(n,n))
 return connected_components(g,directed=False)[1]
def audit(p,f):
 e=np.stack((f,np.roll(f,-1,1)),-1).reshape(-1,2)
 ed,ct=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 print('VFE',len(p),len(f),len(ed),'nonm',sum(ct>2),'euler',len(p)-len(ed)+len(f))
 for g in [e,ed[ct==1]]:
  if not len(g):continue
  u=comps(len(p),g);ii=np.bincount(u);rr=np.flatnonzero(ii>1)
  for j in rr[ii[rr].argsort()[::-1][:12]]:
   q=p[u==j];print(' part' if g is e else ' rim',len(q),q.min(0).round(1),q.max(0).round(1))
def section(p,f,z):
 e=np.stack((f,np.roll(f,-1,1)),-1).reshape(-1,2)
 a,b=p[e[:,0]],p[e[:,1]]
 k=(a[:,2]<z)&(b[:,2]>=z)
 a=a[k];b=b[k];return a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
if __name__=='__main__':
 for k in [559,844,848,849,850,959,961,946]:
  p,f,*_=weld(k);print(k);audit(p,f)
  for z in {559:[1202,1220,1240,1260,1280,1300,1320,1330,1340,1350,1360,1370,1380,1390,1410,1430],849:[470,485,515,545,575,625,675,725,775,800,816,836,856,875,900,930],959:[50,80,110,135,160,200,250,300,350,400,450,470],961:[30,45,60,75,90],946:list(range(950,1260,25))}.get(k,[]):
   c=section(p,f,z)
   if k==849:c=c[c[:,0]>0]
   if len(c): print(z,len(c),c.min(0)[:2].round(1),c.max(0)[:2].round(1), 'side', c[np.argmax(c[:,0]),1].round(1))

