import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13fit import *
bf=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
ordered=bf[a[c==1]]
ordered=ordered[(np.max(z[ordered],1)<1419)&(np.min(z[ordered],1)>1150)]
print('edges',len(ordered),'pts',len(np.unique(ordered)),flush=True)
mix=[];tri=[];LUT={}
def add(va,vb,w):
 if w==1:va=vb;w=0
 if w==0:vb=va
 if (va,vb,w)not in LUT:
  LUT[(va,vb,w)]=len(mix)
  mix.append([int(va),int(vb),w])
 return LUT[(va,vb,w)]
for va,vb in ordered:
 n=int(np.ceil(np.max(np.linalg.norm(D[:,va]-D[:,vb],axis=1))/.54))
 g=[add(va,vb,j/n)for j in range(n+1)]
 for u0,v0 in zip(g[:-1],g[1:]):
  tri.extend([[2*v0,2*u0,2*u0+1],[2*v0,2*u0+1,2*v0+1]])
mix=np.array(mix);ia,ib=mix[:,:2].astype('i').T;w=mix[:,2,None]
tri=np.array(tri,dtype='i')
EX=dict(np.load(T/'Z1_extra.npz'))
W,Lm=np.load(Path(__file__).with_name('skin13gain.npy')).T
j=np.array([2596,2620,2633,2671,2676])
W[j]=0.
W[adj[j].any(0)]*=.2
np.save(U/'skin13alt.npy',np.c_[W,Lm])
DD=D+dv*W[:,None]

pts=DD[:,ia,:]+w*(DD[:,ib,:]-DD[:,ia,:])
mins=10
problem=np.zeros(len(mix),int);vals=[]
for f in ([0,14,25,37,85,130,160,171] if 'brief'in sys.argv else range(172)):
 p=P[f];ll=152;g=k.T[(np.abs(p[k.T,0]).min(1)<ll)&(p[k.T,2].max(1)>pts[f,:,2].min()-20)&(p[k.T,2].min(1)<pts[f,:,2].max()+20)]
 ts=tree(p,g);ts2=tree(EX['p'][f],EX['f'][f]);trD=tree(DD[f],F)
 res=[ts.find_nearest(v)for v in pts[f]];rf=[ts2.find_nearest(v)for v in pts[f]]
 dist=np.array([z[3]for z in res])
 target=np.array([z[0][:]for z in res])
 q=np.zeros((len(mix)*2,3))
 q[0::2]=pts[f]
 lx=np.array([a[3]for a in rf])
 if 'proximity'in sys.argv:
  r2=np.array([a[0][:]for a in rf])
  target=np.where((lx<dist)[:,None],r2,target);dist=np.minimum(lx,dist)
 q[1::2]=pts[f]+(target-pts[f])*(1-np.minimum(.12/np.maximum(dist,.0002),.95))[:,None]
 tr=tree(q,tri)
 h=hits(tr,ts)
 se=selfcheck(tr,tri)
 fc=hits(tr,ts2);dc=hits(trD,ts2)
 if len(h)or len(se)or len(fc)or len(dc):
  print('info',f,len(h),len(se),len(fc),len(dc),'face',mix[np.unique(tri[fc[:,0]]//2)[:1]],'self', mix[np.unique(tri[se[:,0]]//2)[:1]],flush=True)
  print('hit',f,len(h),len(se),mix[tri[h[:1,0]]//2].tolist(),flush=True)
  if len(h):np.add.at(problem,(tri[h[:,0]]//2).ravel(),1)
 vals.append([dist.min(),np.median(dist),dist.max()])
print('results',len(mix),len(tri),max(problem),np.sum(problem>0),np.min(vals,axis=0),np.max(vals,axis=0),flush=True)
np.savez(U/'skin13alt.npz',mix=mix,t=tri)
