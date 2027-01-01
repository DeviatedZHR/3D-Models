from roll541peak import *
def solve(s=1.75,r=.526,maxiter=30,strict=0,stiff=0.0):
 M=P[:,1]>30
 D=V.copy()
 ws=np.ones(len(P))
 ws[np.array([129,133,138,142,146,151,220,223,227,229,236])]=0
 x=np.minimum(hi*.972,a0*np.where(M[L],s,1.67))
 y=lo*r/.504
 select=(a.min(0)<y*1.18)|(a.max(0)>x*.76)
 select=np.minimum(select,~((ws[L]+ws[H])==0))
 sel=np.flatnonzero(select)
 ll=L[sel];hh=H[sel]
 n=np.bincount(np.r_[ll,hh],minlength=len(P))
 u=ws[ll]/np.maximum(ws[ll]+ws[hh],.01);w=1-u
 for k in range(maxiter):
  q=D[:,ll]-D[:,hh];l=norm(q)
  B=(np.clip(l,y[sel],x[sel])/np.maximum(.0001,l)-1)[:,:,None]*q
  delta=np.zeros_like(D);cnt=np.zeros_like(D[:,:,0])
  np.add.at(delta,(slice(None),ll),B*u[None,:,None]);np.add.at(delta,(slice(None),hh),-B*w[None,:,None])
  np.add.at(cnt,(slice(None),ll),u[None,:]*(norm(B)>.001));np.add.at(cnt,(slice(None),hh),w[None,:]*(norm(B)>.001))
  D+=delta*(.42/np.maximum(.5,cnt))[:,:,None]
  if stiff>0:D-=stiff*(D-V)
 return D
if __name__=='__main__':
 variants=[]
 for s in (1.83,1.75,1.66):
  for r in (.51,.53):
   for t in (0,.016):
    D=solve(s,r,20,0,t);print(s,r,t,end=' ');stats(D);variants.append(D)
 np.save(T/'rollproposed.npy',np.array(variants,'f'))
