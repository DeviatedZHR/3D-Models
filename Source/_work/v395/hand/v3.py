from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
def norm(v):return np.linalg.norm(v)
def unit(v):return v/max(1e-5,norm(v))
def ramp(t,a,b):
 q=np.clip((t-a)/(b-a),0,1);return q*q*(3-2*q)
def project(X,tr,n,dist=300.):
 # measured oriented support via the evaluated triangles
 base=X+n*dist
 inv=tuple(-n)
 return max((dist-pt[3]for v in base.tolist() if (pt:=tr.ray_cast(v,inv,dist*1.4))[3]!=None),default=-150)
def solve(d,F):
 pel=d['T'][1:3].mean(0);axis=d['T'][1]-d['T'][2];axis[2]=0;axis=unit(axis);U=np.array([0.,0.,1.]);fw=np.cross(axis,U)
 W=[d['w'+h]-pel for h in 'LR'];P=[d[str(j)]for j in (6,7)];A=[d[str(j)]for j in (8,9)]
 def tr(keys):
  V=[];T=[];i=0
  for k in keys:
   k=str(k);V.append(d[k]);T.append(F[k]+i);i+=len(d[k])
  return BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(T).tolist(),all_triangles=True)
 leg=tr([4]);cloth=tr([0,1,2,3]);field=np.zeros((2,3));q=[]
 down=ramp(pel[2],852,770)
 for j,w in enumerate(W):
  h=(1-j*2);x=w@axis*h;y=w@fw;z=w[2]
  side=axis*h
  a=unit(side+.45*np.clip(y/130,-.7,1)*fw)
  if z>365:q.append([0.]*8);continue
  clasp=ramp(x,161,117)*ramp(y,30,73)*ramp(z,20,78)*(1-down)
  lap=down*ramp(y,73,157)*ramp(z,5,81)
  release=down*ramp(y,64,152)*(1-ramp(z,5,81))
  # hand contact normal on garment 
  n=unit(a*(1-clasp-lap-release)+fw*clasp+U*lap+release*unit(fw*1.2+side))
  delta=field[j]
  if lap>.25:
   delta+=lap*max(0,83-x)*side
   delta+=lap*min(52.,max(0.,project(A[j]+delta,cloth,fw)-21))*fw
  arm=P[j]+delta
  lo=project(arm,leg,n)
  cf=project(arm,cloth,n,124 if lap>.45 else 300)
  # protect skin; pressure against material is handed over to the panel solver
  near=project(A[j]+delta,leg,n)
  upper=project(A[j]+delta,cloth,n)
  normal=max(0,lo+7,min(16,cf*.24),near-68)
  normal=max(normal,min(max(0,cf-42),60)*down)
  if clasp>.1:normal=max(normal,clasp*max(0,cf+4))
  if lap>.92:normal=max(lo+4,min(74.,cf+1),-24.)
  if release>.5:normal=max(normal,lo+21)
  bare=min(normal,157.)
  delta+=n*bare
  q.append([x,y,z,clasp,lap,lo,cf,normal])
 if q[0][3]+q[1][3]>.35 and np.linalg.norm(W[0]-W[1])<284:
  # Find the least separating shift for clasped palms in the actor's captured layering.
  from mathutils.kdtree import KDTree
  n=unit(fw*.42+U*.905);a=P[0]+field[0];b=P[1]+field[1]
  M=np.stack([axis,np.cross(n,axis),n],1);a=a@M;b=b@M
  K=KDTree(len(a))
  for i,v in enumerate(a):K.insert((v[0],v[1],0.),i)
  K.balance()
  depth=max((a[i,2]-v[2]-.05*r**2 for v in b for _,i,r in K.find_range((v[0],v[1],0.),5.)),default=-1.)
  d=n*max(0,min(96,depth+5))
  field[1]+=.63*d
  field[0]-=.37*d
  off=max(0,max(project(P[i]+field[i],cloth,fw)+1 for i in range(2)))
  field+=fw*min(40,off)
 for j in range(2):
  # Small velocity-aware safety margin only on the departure from the lap.
  h=1-2*j
  if q[j][1]>86 and down>.05 and q[j][4]<.95:
   n=unit(fw*.95+axis*h+.3*U)
   gap=project(P[j]+field[j],leg,n)
   field[j]+=n*np.clip(10+gap,0,27)*down
 return field,q
def smooth(T,v,first,last):
 tt=np.arange(first,last+1)
 D=np.array([np.interp(tt,T,l) for l in v.reshape(len(T),-1).T]).T
 x=np.arange(-6,7);w=np.exp(-x*x/(2*1.5**2));w/=w.sum();D=np.pad(D,((6,6),(0,0)),mode='edge')
 return np.stack([np.convolve(a,w,'valid')for a in D.T],1).reshape(len(tt),2,3)

if __name__=='__main__':
 T=np.array(sorted(int(f.stem[1:])for f in path.glob('f[0-9]*.npz')));F=dict(np.load(path/'F.npz'));v=[];infos={}
 for t in T:
  V,Q=solve(dict(np.load(path/f'f{t}.npz')),F);v.append(V);infos[str(t)]=np.round(Q,2).tolist()
  if t%60==41:print('processed',t,flush=True)
 D=smooth(T,np.array(v),701,1276)
 np.save(path/'ray.npy',D)
 (path/'info.json').write_text(json.dumps(infos),'utf8')
 print(np.linalg.norm(D,axis=2).mean(0),np.linalg.norm(D[391:],axis=2).mean(0),flush=True)
 for t in [740,790,801,813,844,893,914,920,930,939,944,970,1000,1051,1065,1115,1146,1192,1238]:print(t,D[t-701].round(1).tolist())
