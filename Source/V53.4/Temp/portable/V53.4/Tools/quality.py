"""Tangent-plane improvement of patch triangles. No old vertex is an optimization variable."""
from shell import *
from scipy.optimize import minimize
def improve(q,v,t):
 p=np.vstack([q,v])
 f=np.asarray(t); a,b,c=p[f].transpose(1,0,2);n=np.cross(b-a,c-a)
 vn=np.zeros_like(p)
 for i in range(3):np.add.at(vn,f[:,i],n)
 vn=unit(vn)
 def shape(a,b,c):
  den=np.sum((b-a)**2+(c-b)**2+(a-c)**2,axis=1)
  norm=np.cross(b-a,c-a);qual=np.sqrt(12.)*lens(norm)/den
  return qual,den,unit(norm)
 quality,_,_=shape(a,b,c)
 ft=f[quality<.425]
 rim=edges(f)[0]
 ids=np.unique(np.r_[ft.ravel(),f[np.isin(f,rim).any(1)].ravel()]);ids=ids[ids>=len(q)]
 if not len(ids):return v
 ff=f[np.isin(f,ids).any(1)]
 a,b,c=p[ff].transpose(1,0,2);quality,_,orig=shape(a,b,c)
 # A small tangential movement redistributes spacing. Do not allow a normal push.
 original=weld(q,G,9)[0]
 NA=unit(np.cross(q[original[:,1]]-q[original[:,0]],q[original[:,2]]-q[original[:,0]]))
 obj={tuple(edge):j for j,tri in enumerate(original) for edge in zip(tri,np.roll(tri,1))}
 lookup={tuple(edge):j for j,tri in enumerate(ff) for edge in zip(tri,np.roll(tri,-1))}
 i,j=np.array([(lookup[tuple(edge)],obj[tuple(edge)]) for edge in rim if tuple(edge)in lookup],int).T
 norm=NA[j];act=vn[ids]
 def tangent(dx):return dx-.67*act*(act*dx).sum(1)[:,None]
 def energy(x):
  dx=tangent(x.reshape(-1,3));u=p.copy();u[ids]+=dx
  a,b,c=u[ff].transpose(1,0,2);s,h,n=shape(a,b,c)
  adj=np.minimum(0,s-.415)
  orient=np.sum(orig*n,axis=1)[:,None]
  err=-.10*(orig-n*orient)/np.maximum(1e-10,lens(np.cross(b-a,c-a))[:,None])
  val=(adj**2).sum()+.10*(1.-orient).sum()
  cs=np.sum(n[i]*norm,axis=1,keepdims=True)
  err_seam=-.38*(norm-n[i]*cs)/np.maximum(1e-10,lens(np.cross(b[i]-a[i],c[i]-a[i]))[:,None])
  val+=.38*(1.-cs).sum()
  np.add.at(err,i,err_seam)
  grad=np.zeros_like(u)
  for j,(z,y,w) in enumerate([(a,b,c),(b,c,a),(c,a,b)]):
   d=(np.sqrt(12.)*np.cross(y-w,n)-2*s[:,None]*(2*z-y-w))/h[:,None]
   np.add.at(grad,ff[:,j],2*(adj[:,None]*d)+np.cross(y-w,err))
  coeff=.00062
  # Barrier on small angles. Endpoints stay on the original seam if they are locked.
  for j,(z,y,w) in enumerate([(a,b,c),(b,c,a),(c,a,b)]):
   u=y-z;v=w-z;l=lens(u);k=lens(v);U=u/l[:,None];V=v/k[:,None]
   cs=(U*V).sum(1)
   bad=cs>.98196
   mu=6800.
   d=cs[bad,None]-.98196
   val+=mu*(d*d).sum()
   gu=2*mu*d*(V[bad]-cs[bad,None]*U[bad])/l[bad,None]
   gv=2*mu*d*(U[bad]-cs[bad,None]*V[bad])/k[bad,None]
   np.add.at(grad,ff[bad,j],-gu-gv)
   np.add.at(grad,ff[bad,(j+1)%3],gu)
   np.add.at(grad,ff[bad,(j+2)%3],gv)
  return val+coeff*(dx**2).sum(),tangent(grad[ids]+2*coeff*dx).ravel()
 x=minimize(energy,np.zeros(3*len(ids)),jac=True,method='L-BFGS-B',options=dict(maxiter=160),bounds=[(-2.7,2.7)]*(3*len(ids)))
 step=tangent(x.x.reshape(-1,3))
 for fac in [1.,.93,.86,.79,.67,.52,.36]:
  out=p.copy();out[ids]+=step*fac
  s,h,n=shape(*out[ff].transpose(1,0,2))
  if np.min((n*orig).sum(1))>.872 and np.min(s)>np.min(quality)*.95:break
 else:return v
 print('tangent',len(ids),fac,'mm maximum',round(lens(step).max()*fac,3),'low ratio before and after',(quality<.28).sum(),(s<.28).sum())
 return out[len(q):]
