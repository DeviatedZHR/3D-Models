"""Contact response beyond primary XPBD. Use thin-layer signed extrusion and lap support probes.
No time identifiers. Solver runs in world mm, inverse fitted to the same skin Jacobian."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import numpy as np,sys,json
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
a=np.load(p/(args[0]+'.npz'));b=np.load(p/(args[1]+'.npz'))
N=a['N'];X0=a['X'];R=a['R'][1:];J=a['J'][1:];T=a['T'];n=len(T);X=X0[1:].copy();ref=X0[0]
def sl(i):return slice(N[i],N[i+1])
F={k:a['F%d'%k]for k in range(15)}
def tree(x,f):return BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
def norm(x):return np.sqrt(np.sum(x*x,axis=-1))
def unit(x):return x/np.maximum(norm(x)[...,None],1.e-7)
def ramp(x,a,b):
 q=np.clip((x-a)/(b-a),0,1);return q*q*(3.-2*q)
def conv(y,g):
 g=np.asarray(g);g=g/g.sum();h=len(g)//2;z=np.pad(y,((h,h),(0,0),(0,0)),mode='edge')
 return sum(v*z[i:i+len(y)]for i,v in enumerate(g))
def mat(i,t):return np.einsum('nijk,ni->njk',R[t][I[i]],W[i])
I={i:a['I%d'%i]for i in range(15)};W={i:a['W%d'%i]for i in range(15)}
def inverse(k,t,delta):
 M=mat(k,t);u,v,w=M.transpose(2,0,1);v1=np.cross(v,w);v2=np.cross(w,u);v3=np.cross(u,v)
 return np.stack([(z*delta).sum(1)for z in (v1,v2,v3)],axis=1)/np.maximum(1.e-4,(u*v1).sum(1))[:,None]
def modes(k,Q):
 idx=np.where(np.abs(Q).max((1,2))>1.e-5)[0]
 D=np.stack([inverse(k,i,Q[i])for i in idx])
 M=D.reshape(len(idx),-1);e,u=np.linalg.eigh(M@M.T);u=u[:,np.argsort(-e)[:min(70,int((e>.0006).sum()))]]
 r=np.abs(u).max(0)+1e-8;v=np.zeros((n,len(r)),'f');v[idx,:]=u/r
 output[f'coef{k}']=v;output[f'mode{k}']=((u*r).T@M).astype('f').reshape(-1,len(Q[0]),3)*.001
 print('field',k,len(idx),float(norm(D).max()),T[min(idx)],T[max(idx)],flush=True)
for k in [2,3,4,5,6,7,8,9,10,11,14]:
 D=b['coef%d'%k]@b['mode%d'%k].reshape(len(b['mode%d'%k]),-1)
 d=D.reshape(n,-1,3)*1000
 for t in range(n):X[t,sl(k)]+=np.einsum('nij,nj->ni',mat(k,t),d[t])
output={};log={};output['T']=T;output['names']=a['names'][:15]
def count(k,x,f):
 a=tree(x[sl(k)],F[k]);u=tree(x[sl(k-2)],F[k-2])
 return a.overlap(u)
for h in range(2):
 k=h+4
 radial=[]
 for x,j in zip(X,J):
  w=j[h*5];el=j[h*5+1];axis=unit(w-el);q=x[sl(k)]-w
  radial.append(-unit(q-np.outer(q@axis,axis)))
 radial=np.array(radial);cor=np.zeros_like(radial)
 first=[]
 for t,x in enumerate(X):
  cuts=count(k,x,t);first.append(len(cuts))
  if not cuts:continue
  # Spatial pressure from intersections between the sleeve turnback and liner.
  ids=np.unique(F[k][np.array(cuts)[:,0]])
  Y=x[sl(k)];near=np.min(norm(Y[:,None]-Y[ids]),axis=1)
  wt=1-ramp(near,6.,36.);d=wt[:,None]*radial[t]
  long=tree(x[sl(k-2)],F[k-2])
  best=len(cuts);choice=0
  for amp in [2.,4.,6.,8.,-1.6,-3.5]:
   nh=len(long.overlap(tree(Y+d*amp,F[k])))
   if nh<best:best=nh;choice=amp
   if not nh:break
  cor[t]=choice*d
 c=conv(cor,[.3,.65,1,.65,.3]);c=.57*c+.38*conv(cor,[.3,1,.3])
 last=[]
 for t,x in enumerate(X):
  Y=tree(x[sl(k)]+c[t],F[k]);last.append(len(Y.overlap(tree(x[sl(k-2)],F[k-2]))))
 print('inside',h,sum(first),sum(last),np.count_nonzero(first),np.count_nonzero(last),flush=True)
 log[k]=[first,last]
 if np.max(abs(c))>0:modes(k,c)
# Sag to the support surface. Weight fades when the pelvis is high or seated at rest.
pan=slice(N[6],N[9]);body=slice(N[17],N[19])
fskin=np.vstack([a['F17'],a['F18']+N[18]-N[17]])
C=np.zeros_like(X[:,pan]);Z=ref[pan,2];trim=ref[sl(14)]
for t,(x,j) in enumerate(zip(X,J)):
 hip=(j[3]+j[8])*.5;knee=(j[4]+j[9])*.5
 up=np.array([0.,0.,1.]);lat=unit((j[3]-j[8])*[1.,1.,0.]);fwd=np.cross(lat,up)
 amt=ramp(float((knee-hip)@fwd),180.,286.)*ramp(hip[2]-knee[2],14.,119.)*ramp(774.,hip[2],hip[2]+65.)
 if amt<1e-4:continue
 bodyTree=tree(x[body],fskin);Y=x[pan];forward=(Y-hip)@fwd
 phi=ramp(Z,923.,775.)*ramp(forward,127.,260.)*ramp(forward,391.,335.)
 ids=np.where(phi>0)[0]
 room=np.zeros(len(Y))
 vec=unit(-up-.12*fwd)
 for i in ids:
  gap=bodyTree.ray_cast(Y[i],vec,81.)[3]
  room[i]=max(0.,(gap if gap!=None else 75.)-10.)
 # Lower envelope over adjacent support prices, spatially regularized on the common panel.
 z=phi*amt*np.minimum(61.,room)
 points=Y[ids].copy();weights=z[ids];D=[]
 for chunk in np.array_split(points,10):
  cost=norm(chunk[:,None,:]-points[None,:,:])
  w=np.maximum(0.,1.-cost/55.)**2
  D.extend((w@weights)/(w.sum(1)+1.e-8))
 z[ids]=np.minimum(room[ids],np.array(D)*1.04)
 C[t]=z[:,None]*vec
C=conv(C,[.17,.56,1,.56,.17]);act=np.where(np.max(abs(C),axis=(1,2))>1.e-4)[0]
tri=np.vstack([F[k]+N[k]-N[6]for k in [6,7,8]])
for t in act:
 B=tree(X[t,body],fskin)
 for lim in [1.,.8,.55,.35,.18,0.]:
  if not tree(X[t,pan]+lim*C[t],tri).overlap(B):break
 if lim<1:print('limit',T[t],lim,flush=True)
 C[t]*=lim
for k in [6,7,8]:
 if len(act):modes(k,C[:,N[k]-N[6]:N[k+1]-N[6]])
# Brooch and ribbons are nontargets. Move rivets only as complete connected assemblies.
lv=F[14];ne=[set([i]) for i in range(len(trim))]
for a1,b1,c1 in lv:
 g=ne[a1]|ne[b1]|ne[c1]
 for z in g:ne[z]=g
Y=np.zeros_like(X[:,sl(14)])
for group in set(tuple(sorted(x))for x in ne):
 idx=np.array(group);r=trim[idx].mean(0);d=norm(ref[pan]-r)
 cid=np.argsort(d)[:5];Y[:,idx]=C[:,cid].mean(1)[:,None]
if np.abs(Y).max()>0:modes(14,Y)
np.savez(p/(args[2]+'.npz'),**output);(p/(args[2]+'.json')).write_text(json.dumps(log))
print('done',flush=True)

