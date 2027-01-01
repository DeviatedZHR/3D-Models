from basefit import *
from scipy.spatial import cKDTree
# Anisotropic shell strain and guide curve fit on each driver basis.
def single(j,f,seed):
 pos=d[str(f)+'p'][:N]+seed
 est=rest[:N]; edge=np.vstack(ei)
 mm=ix[2]; ids=np.flatnonzero((est[:mm,2]<1125))
 snap=np.full(N,len(ids),'i');snap[ids]=np.arange(len(ids))
 # Use a single displacement for seam duplicates.
 valid=(snap[edge].min(1)<len(ids))&(edge[:,1]<mm)
 EE=E[valid];ref=L0[valid];baseV=EE@pos
 near=cKDTree(pos[:mm]).query_pairs(6.5,output_type='ndarray')
 near=near[snap[near].min(1)<len(ids)]
 near=near[(L(est[near[:,0]]-est[near[:,1]])<11.)]
 G=incidence(*near.T,N)
 reg=.75/(L(G@pos)+.33)**1.6
 reg=np.minimum(reg,2.)
 sr=(.2/(L(baseV)+.25)**1.08)
 smooth=(G.T@sp.diags(reg)@G+EE.T@sp.diags(sr)@EE)[ids][:,ids]
 near=cKDTree(est[ids]).query_pairs(.001,output_type='ndarray')
 # Stiffly couple all points originally coincident in rest and in pose.
 near=near[L(pos[ids[near[:,0]]]-pos[ids[near[:,1]]])<.01]
 if len(near):
  D=incidence(*near.T,len(ids));smooth+=D.T@D*5
 ap0=A@pos;A0=A[:,ids];E0=EE[:,ids]
 limit=[1.225,1.275,1.3,1.34][j]
 # Maintain seat and clasp. Allow fabric to redistribute over the front.
 w0=.002+.19*s(est[ids,2],1075,1125)+.04*s(pos[ids,2],538,517)
 w0+=.009*s(est[ids,1],31,119)*s(abs(est[ids,0]),140,86)
 target=np.where(isv,1.,[1.012,1.016,1.017,1.02][j])
 wpath=np.where(isv,5500.,8200.)
 def fn(u):
  m=u.reshape(-1,3)
  dv=E0@m;v=baseV+dv;lr=L(v)+1e-9
  extra=lr-ref;stretch=np.maximum(0,lr-limit*ref)
  W1=.036/(ref+2); W2=.115/(ref+1.)
  cost=W1@(extra**2)+W2@(stretch**2)
  g=E0.T@(((W1*extra+W2*stretch)/lr)[:,None]*v)
  w=A0@m+ap0;l=L(w)+1e-9;err=(C@l)/ls-target
  cost+=wpath@(err**2);g+=A0.T@(w*((C.T@(err*wpath/ls))/l)[:,None])
  k=smooth@m+w0[:,None]*m;cost+=np.sum(k*m);g+=k
  return cost,2*g.ravel()
 x0=np.zeros(len(ids)*3)
 res=minimize(fn,x0,method='L-BFGS-B',jac=True,options={'maxiter':115,'ftol':5e-8})
 off=seed.copy();off[ids]+=res.x.reshape(-1,3)
 print(j,f,res.nit,np.round(L(off[ids]-seed[ids]).max(),2),res.fun,flush=True)
 return off
if __name__=='__main__':
 X=np.load(T/'guide.npy')
 for i,f in enumerate([144,150,153,160]):X[i]=single(i,f,X[i])
 np.save(T/'pre.npy',X)
 for i in [140,144,146,150,153,160,165,168]:check(X,i)
 h=get(X);np.save(T/'h0.npy',h);print('hit',len(h),np.unique(np.searchsorted(ix,h[:,[1,4]],side='right')-1,axis=0,return_counts=True))
