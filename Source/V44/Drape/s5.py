from solve import *
from guard import *
import sys
def sleeves():
 # Compress only the interior parts of the sleeve, based on the local torso clearance.
 D={}
 for side,s,c in [(1,938,941),(-1,939,942)]:
  a=coords(c)
  w=blur(a.mean(1),1.)
  for j in [s,c]:
   pts=coords(j)
   x,y,h=pts.transpose(2,0,1)
   # smooth elliptical lower torso and upper skirt clearance envelope
   minx=.115+.07*smooth(h,1.125,.912)
   d=minx-np.sqrt(x**2+1.27*(y+.012)**2)
   contact=smooth(d,-.011,.034)
   facing=smooth(side*x-w[:,None,0]*side,.026,-.071)
   rate=smooth(h,1.203,1.095)*smooth(h,.76,.843)
   if j==s:rate*=smooth(P[s][:,2],1.258,1.123)
   dx=side*rate*contact*facing*(.017+.042*smooth(d,.018,.085))
   W=weigh(P[j],P[j],.015)
   corr=blur((W@dx.T).T,.76)
   D[j]=np.zeros_like(pts);D[j][:,:,0]=corr
 return D
def pressure(X,P0,D):
 delta=np.zeros_like(X)
 W=weigh(P0,P0,.016,.010)
 for side in [1,-1]:
  for j,(p,n,r,cap) in enumerate(handproxies(side)):
   if j==1:p=p+D[941 if side==1 else 942]
   if j==2:p=p+D[938 if side==1 else 939][:,::2]
   if j==0:
    h=848 if side==1 else 844
    p=coords(h)[:,np.flatnonzero(H[h])[::4]]
    n[:,2]*=1.60
    n[:,1]*=1.25
    n=orient(n)
    r=.019
   amt=push(X+delta,p,n,r,cap)
   taper=smooth(side*P0[:,0],-.119,-.023)[None,:]
   amt*=taper*smooth(P0[:,2],1.138 if j==0 else 1.238,1.04 if j==0 else 1.095)[None,:]
   if j>0:amt*=.87
   amt=blur(amt,.42)
   amt=amt*.51+(W@amt.T).T*.49
   delta-=n[:,None,:]*amt[...,None]
   if j==0:
    # reclining chest vs. hands supported on the lap, push the coat toward ribs, away from the lap.
    n2=n.copy()
    n2[:,0]*=.25;n2[:,1]=-.55;n2[:,2]=-.80
    n2=orient(n2)
    amt=push(X+delta,p,n2,.0185,.044)
    amt*=taper*smooth(P0[:,2],1.04,1.14)[None,:]*smooth(P0[:,2],1.265,1.205)[None,:]
    amt=blur(amt,.53)
    amt=amt*.26+(W@amt.T).T*.74
    delta-=n2[:,None,:]*amt[...,None]
 return delta
def solve():
 start=time.time()
 p=np.concatenate([P[n] for n in Cl])
 x=np.concatenate([coords(n) for n in Cl],1)
 active=p[:,2]<1.265
 q=p[active];u=x[:,active]
 y=cloth(q,u);y=cloth(q,y);print('drape',time.time()-start,flush=True)
 D=sleeves()
 d=pressure(y,q,D);print('contact',time.time()-start,flush=True)
 y+=d
 v=blur((y-u),.4)
 body=np.concatenate([coords(n) for n in [849,850]],1)
 tris=np.concatenate([I[849],I[850]+len(P[849])]).astype(np.uint32)
 margin=np.repeat([.016,.013,.010],[len(P[n])for n in Cl])[active].astype('f')
 lim=protect(u,v,body,tris,margin)
 W=weigh(q,q,.013)
 soften=((W@(1-lim.T)).T)
 v*=np.minimum(lim,(1-1.60*soften).clip(0,1))[...,None]
 # Dampen pressure at close-fitting waist and upper pant band.
 guard=smooth(q[:,2],.842,.925)*smooth(q[:,2],1.04,.92)*smooth(abs(q[:,0]),.085,.14)*smooth(abs(q[:,1]),.102,.04)*smooth(abs(q[:,0]),.21,.17)
 v*=1.-.887*guard[None,:,None]
 # Residual contact projection, softer than the first impact but closer to the local hand-to-waist normal.
 W=weigh(q,q,.011)
 for side in [1,-1]:
  h,n,_,_=handproxies(side)[0]
  n[:,1]*=2.18
  n[:,2]*=2.
  n=orient(n)
  mask=smooth(q[:,2],1.12,1.0)*smooth(side*q[:,0],-.102,-.005)
  amt=push(u+v,h,n,.013,.042)*mask[None,:]
  amt=blur(amt,.53)
  amt=.50*(W@amt.T).T+.50*amt
  v-=n[:,None,:]*amt[...,None]
 v*=protect(u,v,body,tris,margin*.87)[...,None]
 # Conform the inner wall of cuffs and sleeve roots to the moving hip envelope, retaining the outer silhouette.
 for side,c,ss in [(1,941,938),(-1,942,939)]:
  center=blur(coords(c).mean(1),.72)
  fac=smooth(abs(center[:,1]),.118,.055)*smooth(side*center[:,0],.246,.197)*smooth(center[:,2],1.08,.968)
  fac*=smooth(side*center[:,0],.124,.165)
  for j in [c,ss]:
   x,y,z=(coords(j)+D[j]).transpose(2,0,1)
   guard=.117+.057*smooth(z,1.096,.918)-1.81*(y+.014)**2
   if j==ss:guard-=.004
   dx=(guard-x*side)
   dx=.5*(dx+np.sqrt(dx**2+.000037))
   gate=smooth(side*x,.20,.163)*smooth(z,1.116,1.014)
   D[j][...,0]+=side*fac[:,None]*gate*dx

 v*=smooth(length(v),.0003,.0015)[...,None]
 delta=np.zeros((len(frames),len(p),3),dtype="f")
 delta[:,active]=v
 chunks=np.split(delta,np.cumsum([len(P[n])for n in Cl])[:-1],axis=1)
 data={n:outloc(z)for n,z in zip(Cl,chunks)}
 for n in [951,952,953]:data[n]=outloc(shell(q,v,n))
 for n in D:data[n]=outloc(D[n])
 np.savez(S/(sys.argv[1]+'.npz'),frames=frames,**{'Game_%04d'%n:z for n,z in data.items()})
 for n,v in data.items():print(n,v.shape,mm(np.percentile(length(v),[90,99,100])))
 print('solved',time.time()-start,flush=True)
if __name__=='__main__':solve()
