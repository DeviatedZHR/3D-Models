"""E3-C pose refinement. Time is fixed. Compare wrist speed and palm support with B."""
from arm import *
from scipy.optimize import minimize

def enhance(a,q0):
 if not np.any(q0):return q0
 n=a.n;q=q0.copy()
 D=np.kron(a.D1,eye(3));DD=np.kron(a.D2,eye(3))
 base=np.kron(eye(n)+a.D1.T@a.D1*8+a.D2.T@a.D2*39,eye(7))*78**2
 ids=np.arange(n*7).reshape(n,7)
 _,W0,*_=a.fk(q0)
 ws=drive.body['weights'][a.ids];bn=drive.body['ids'][a.ids]
 root=41+27*a.s;prox=bn[np.arange(len(ws)),ws.argmax(1)]==root
 # Split each sample relative to the wrist into hand and forearm influences.
 # The forearm rigid domain and the hand rigid domain have distinct Jacobians.
 fore=ws*(bn<root)
 assert set(bn[fore>0])<={root-1,root-2}
 R,B=gl.matrices(a.a)
 rel=drive.body['pos'][a.ids].astype(float)
 Xf=np.zeros_like(a.X)
 for k in range(4):
  j=bn[:,k]
  Xf+=fore[:,k][None,:,None]*(mv(R[:,j],(rel-gl.bind[j])[None])*1000+B[:,j]*1000-a.W[:,None])
 for step in range(10):
  E,W,C,J,jac,g=a.fk(q)
  U=exp(q[:,:3])@exp(q[:,3:4]*a.h)
  hand=(a.X-Xf)@C.swapaxes(1,2)
  X=W[:,None]+hand+Xf@U.swapaxes(1,2)
  data=query_seq(a.obs,X);gap=data[:,:,0]
  H=base.copy();b=base@(q0-q).ravel()
  def add(j,v,k):
   nonlocal H,b
   H+=k*k*(j.T@j);b+=k*k*(j.T@v.ravel())
  M=block_diag(*J)
  add(M,W0-W,.7)
  add(D@M,-a.D1@(W-a.W),1.7 if not a.support else .95)
  add(DD@M,-a.D2@(W-a.W),4.)
  vel=a.D1@W;direction=unit(vel)
  proj=block_diag(*direction)
  add(proj@D@M,norm(a.D1@a.W,axis=1)-norm(vel,axis=1),18 if a.support else 14)
  if a.support:
   p=W+mv(C,a.palm);T=block_diag(*a.tan)
   add(T@D@block_diag(*jac(p)),T@(a.vel-a.D1@p).ravel(),4.5)
  elif a.sliding:
   p=W+mv(C,a.palm)
   add(D@block_diag(*jac(p)),a.D1@(a.W+a.palm-p),3.5)
  G=[];rhs=[];ix=[]
  for i in range(n):
   def grad(k):
    p=X[i,k];v=data[i,k,1:4]
    return np.r_[np.cross(p-a.S[i],v)@g[0][i],np.cross(p-E[i],v)@g[1][i],np.cross(hand[i,k],v)@g[2][i]]
   if a.support:
    picks=np.flatnonzero(prox)
    # Encourage a proximal patch rather than pulling a fingertip towards the leg.
    old=[]
    for k in picks[np.argsort(gap[i,picks])]:
     p=X[i,k]
     if len(old)>=3:break
     if old and np.min(norm(np.array(old)-p,axis=1))<7:continue
     old.append(p)
     v=grad(k);z=ids[i];coef=[16,6,4][len(old)-1]**2
     H[np.ix_(z,z)]+=coef*np.outer(v,v)
     b[z]+=coef*v*(1.20-gap[i,k])
   clearance=.85 if a.support else 1.6
   used=[]
   for k in np.argsort(gap[i]):
    p=X[i,k]
    if gap[i,k]>clearance+9 or len(used)>=14:break
    if used and np.min(norm(np.array(used)-p,axis=1))<6:continue
    used.append(p);r=np.zeros(7*n);r[ids[i]]=grad(k)
    G.append(r);rhs.append(clearance-gap[i,k])
  if not G:break
  G=np.stack(G);rhs=np.array(rhs)
  mat=solve(H,np.column_stack([b,G.T]),assume_a='pos')
  d=mat[:,0];L=mat[:,1:]
  A=G@L+eye(len(G))*.00005;v=G@d-rhs
  def obj(x):
   grad=A@x+v
   return .5*x@(grad+v),grad
  sol=minimize(obj,np.zeros(len(v)),jac=True,bounds=[(0,None)]*len(v),method='L-BFGS-B',options={'maxiter':500,'ftol':1e-12,'gtol':1e-7})
  delta=(d+L@sol.x).reshape(n,7)
  q=a.limit(q+.78*cliplen(delta,.085))
  if norm(delta,axis=1).max()<.00015:break
 return q

def run():
 dest=P/'tempo';dest.mkdir();start=time.perf_counter();rows=[];sources=refs()
 for c in ['rise','seat','wrist']:
  seed=np.load(P/'ik'/(c+'.npz'))
  outputs=[];Q=[]
  for i,(lo,hi,phase) in enumerate(windows[c]):
   now=time.perf_counter();a=motion(c)[span(lo,hi)-1]
   x=body(a);s=[obstacle(y)for y in x]
   result=a.copy();states=[]
   for side in (0,1):
    k=Arm(a,side,x,s,phase);q=enhance(k,seed['angles'][i,side]);states.append(q)
    result=retarget(result,q,side)
   sec=time.perf_counter()-now;Q.append(states);outputs.append(result)
   y=body(result);v=[obstacle(z)for z in y]
   for side in (0,1):
    j=41+27*side;f=fingers(side);w=drive.body['weights'][f]
    p=drive.body['ids'][f][np.arange(len(f)),w.argmax(1)]==j
    g=query_seq(v,y[:,f])[:,:,0][margin:-margin]
    u,r=[z[margin:-margin,j,4:].astype(float)*1000 for z in [a,result]]
    du,dr=[norm(np.diff(z,axis=0),axis=1)for z in (u,r)]
    d=dict(clip=c,lo=lo,side='LR'[side],phase=phase,min_gap_mm=g.min(),palm_low=g[:,p].min(),palm_high=g[:,p].min(1).max(),peak_offset_mm=norm(r-u,axis=1).max(),path_in=du.sum(),path_out=dr.sum(),v_corr=np.corrcoef(du,dr)[0,1],peak_shift=int(dr.argmax()-du.argmax()),time_s=sec)
    rows.append(d);print(c,lo,side,'gap/palmMax/path/vCorr/shift',np.round([d['min_gap_mm'],d['palm_high'],d['path_out'],d['v_corr'],d['peak_shift']],3),flush=True)
  np.savez_compressed(dest/(c+'.npz'),padded=np.stack(outputs),angles=np.stack(Q))
 assert refs()==sources
 table(dest/'ik.csv',rows)
 log(dest/'run.json',dict(time_s=time.perf_counter()-start,sha=sha(P/'tempo.py')))
if __name__=='__main__':run()
