from assess import *
from make import smooth
def trial(mx=.44,extra=0.,h0=1040,h1=875,xr=120,plateau=0):
 X,Y,Z=p.T
 e=smooth((-Y+0.)/96.)*smooth((214-np.abs(X))/xr)*smooth((h0-Z)/(h0-h1))*smooth((np.abs(X)-plateau)/55.)
 th=np.where(X>0,101,109)
 old=np.sum(np.where(ids==th[:,None],w,0.),axis=1)
 target=mx+extra*smooth((890-Z)/120.)
 goal=(target-old)*e
 # smooth target field over 3 topological hops
 if 0:pass
 return np.clip(goal/np.maximum(.0001,1.-old),0,1)
def scan(params):
 tests=[]
 for name,j in [('seat',64),('seat',107),('seat',117),('happy',52)]:
  R,B,V,d=get(name,j)
  A=lbs(p,ids,w,R,B)
  th=np.where(p[:,0]>0,101,109)
  H=np.einsum('nij,nj->ni',R[th],p-sk.bind[th]*1e3)+B[th]
  tests.append((V,A,H))
 for q in params:
  u=trial(*q)[:,None];out=[]
  for i,(V,A,H) in enumerate(tests):
   P=(A+u*(H-A))*.001
   g=gap(V*.001,P[[264,2330] if i!=3 else [264]])
   e=intersections(946,P,np.ones(len(p),bool))
   out.append((e[0],round(e[1]),int(np.rint(g[0,0])),int(np.rint(g[-1,0]))))
  print(q,out,flush=True)
if __name__=='__main__':
 scan([(m,ex,hi,h1,120)for m in [.40,.44,.48,.57] for ex in [0,.18] for hi,h1 in [(1040,875),(1030,800)]])

