from roll541peak import *
def solve(s=1.66,r=.525,maxiter=16):
 x=np.minimum(hi*.98,a0*np.where(P[L,1]>30,s,1.64));y=lo*r/.504
 select=(a.min(0)<y)|(a.max(0)>x)
 pin=np.array([129,133,138,142,146,151,220,223,227,229,236])
 for iteration in range(8):
  D=V.copy()
  sel=np.flatnonzero(select)
  ll=L[sel];hh=H[sel]
  for k in range(maxiter):
   q=D[:,ll]-D[:,hh];l=norm(q)
   step=np.clip(l,y[sel],x[sel])-l
   B=step[:,:,None]*q/np.maximum(.0001,l[:,:,None])
   delta=np.zeros_like(D);cnt=np.zeros_like(D[:,:,0])
   np.add.at(delta,(slice(None),ll),B);np.add.at(delta,(slice(None),hh),-B)
   np.add.at(cnt,(slice(None),ll),(abs(step)>.001));np.add.at(cnt,(slice(None),hh),(abs(step)>.001))
   D+=delta*(.42/np.maximum(1,cnt))[:,:,None]
   D[:,pin]=V[:,pin]
   t=D-V
   D=V+t*np.minimum(1.,9.90/np.maximum(.0001,norm(t)))[:,:,None]
  b=norm(D[:,L]-D[:,H]);new=select|(b.min(0)<y)|(b.max(0)>x)
  print('iter',iteration,sum(select),sum(new),np.bincount(np.r_[ll,hh]).max())
  if np.array_equal(new,select):break
  select=new
 print('template',s,r,maxiter)
 ids=np.where(np.max(b/a0,axis=0)>s+.015)[0]
 print('peak',np.c_[e[ids],(b/a0).max(0)[ids]].round(2)[:9]);stats(D)
 return D,np.c_[ll,hh,y[sel],x[sel]]
if __name__=='__main__':
 candidates=[]
 for i,(s,r,it) in enumerate([(1.84,.531,18),(1.82,.53,28),(1.72,.53,22),(1.89,.53,14)]):
  d,bounds=solve(s,r,it)
  np.savez(T/f'roll_guard{i}.npz',bounds=bounds,it=it)
  candidates.append(d)
 np.save(T/'rollcandidate.npy',np.array(candidates,'f'))
