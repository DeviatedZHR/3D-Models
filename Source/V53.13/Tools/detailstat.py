from pathlib import Path
import sys,numpy as np,json
from numba import njit
R=Path(__file__).resolve().parents[1]
sys.path.append(str(R.parent/'V53.11/FoldStudy/Tools'))
from measure import mesh,k
L=lambda a:np.linalg.norm(a,axis=-1)
@njit(cache=True)
def floor(p,t):
 buf=np.full((580,960),200.)
 for a,b,c in t:
  ax,ay,az=p[a];bx,by,bz=p[b];cx,cy,cz=p[c]
  if min(az,bz,cz)>550:continue
  l=max(0,int((min(ax,bx,cx)+240)*2));r=min(959,int((max(ax,bx,cx)+240)*2))
  u=max(0,int((min(ay,by,cy)-20)*2));v=min(579,int((max(ay,by,cy)-20)*2))
  bx-=ax;by-=ay;bz-=az;cx-=ax;cy-=ay;cz-=az;det=bx*cy-by*cx
  if abs(det)<1.e-10:continue
  for j in range(u,v+1):
   for i in range(l,r+1):
    x=(i+.5)*.5-240-ax;y=(j+.5)*.5+20-ay
    m=(x*cy-y*cx)/det;n=(bx*y-by*x)/det
    if min(m,n,1.-m-n)>=0:
     buf[j,i]=min(buf[j,i],az+bz*m+cz*n-515.)
 return buf
def creases(v,t):
 p=v[0]
 tri=t[(p[t,2].mean(1)<1050)&(p[t,1].mean(1)>20)]
 a,b,c=p[tri].transpose(1,0,2)
 area=L(np.cross(b-a,c-a))*.5
 e=k.edges(tri)
 en=np.sort(np.stack([tri,np.roll(tri,1,axis=1)],-1),-1).reshape(-1,2)
 ind=np.lexsort(en.T);ii=np.flatnonzero((np.diff(en[ind],axis=0)==0).all(1))
 t1,t2=ind[ii]//3,ind[ii+1]//3;ed=en[ind[ii]];l=L(p[ed[:,0]]-p[ed[:,1]])
 # Ignore designed sharp seams and very thin bevels when measuring creases.
 def normals(x):
  a,b,c=x[tri].transpose(1,0,2);n=np.cross(b-a,c-a)
  return n/np.maximum(L(n)[:,None],1.e-12)
 def theta(x):
  n=normals(x);return np.rad2deg(np.arccos(np.clip((n[t1]*n[t2]).sum(1),-1,1)))
 base=theta(p);sel=(base<24)&(l>3)&(area[t1]>3)&(area[t2]>3)
 edge0=L(p[e[:,0]]-p[e[:,1]])
 e=e[edge0>1];ell=edge0[edge0>1];m0=L(p[tri]-np.roll(p[tri],1,axis=1))
 for j,x in enumerate(v):
  if j<130:continue
  angle=theta(x)[sel];rat=L(x[e[:,0]]-x[e[:,1]])/ell;new=L(x[tri]-np.roll(x[tri],1,axis=1))
  ex=(new>1.2*m0)&(m0>1)
  yield j,dict(crease95=np.percentile(angle,95),creaseMean=np.average(angle,weights=l[sel]),sharp=np.sum((angle>45)*l[sel])/l[sel].sum(),p95=np.percentile(rat,95),p99=np.percentile(rat,99),peak=rat.max(),excess=area[ex.any(1)].sum()/area.sum(),zmin=x[np.unique(tri),2].min()-515.)
def calc(tag,meshes):
 grids=[];r={}
 for nam,(v,t) in meshes.items():
  r[nam]=dict(creases(v,t));arr=floor(v[160],t);grids.append(arr)
  r[nam][160].update(contact=[float(np.sum(arr<=h)/400)for h in (1,2,3,5,10)])
  print(tag,nam,{a:round(float(b),4) if type(b)!=list else b for a,b in r[nam][160].items()},flush=True)
 grid=np.minimum(*grids);r['seat']=[float((grid<=h).sum()/400)for h in (1,2,3,5,10)]
 print('seat',r['seat'])
 np.save(R/'Temp'/('seat'+tag+'.npy'),grid)
 return r
if __name__=='__main__':
 if 'quick'in sys.argv:
  from projection import *
  R=T.parent
  for arg in sys.argv[2:]:
   X=np.load(T/(arg+'.npy')) if arg!='Z1'else np.zeros((4,N,3))
   p=np.zeros((172,nz,3));p[0]=rest[:nz]
   for i in frames:p[i]=d[str(i)+'p'][:nz]+off(X,i)[:nz]
   p[130:132]=p[0];p[170:]=p[0]
   calc(arg,{n:(p,d['0t'+n])for n in ['Dress','0940']})
   for fi in [144,157,160,165]:check(X,fi)
 else:
  out={}
  for tag,F in [('Z1',R.parent/'V53.12/Temp'),('A1',R/'Temp')]:
   out[tag]=calc(tag,{n:mesh(n,F,tag)for n in ['Dress','0940']})
  (R/'Audit/rear.json').write_text(json.dumps(out,default=float,allow_nan=False),'utf8')
