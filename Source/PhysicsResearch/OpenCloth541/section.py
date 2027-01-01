"""Diagnostic slices directly from the triangular meshes at frame 161."""
from proxy import *
from pose import displace
def slice2d(v,f,z):
 a=v[f];q=a[:,:,2]
 a=a[(q.min(1)<=z)&(q.max(1)>z)]
 b=np.roll(a,1,axis=1);sel=(a[:,:,2]>z)!=(b[:,:,2]>z)
 a=a[sel];b=b[sel]
 c=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
 return c[:,:2].reshape((-1,2,2))
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def hits(q,r):
 a=q[:,None,0];b=r[None,:,0];v=q[:,None,1]-a;u=r[None,:,1]-b;d=cross(v,u)
 s=cross(b-a,u)/np.where(abs(d)>1e-8,d,np.nan);t=cross(b-a,v)/np.where(abs(d)>1e-8,d,np.nan)
 ok=(s>=0)&(s<1)&(t>=0)&(t<1)
 return (a+s[...,None]*v)[ok]
def actual():
 y,g=load('out');v,f=load('mid');i=161;dis=displace(y[i],np.load(T/'fit.npz')['features'])
 return y[i],frame(g,i),v[i],frame(f,i),dis
if __name__=='__main__':
 y,g,v,f,d=actual()
 for z in np.arange(666.25,697.,2.):
  a=slice2d(v,f,z);b=slice2d(y,g,z);c=slice2d(y+d,g,z);pt=hits(a,b)
  if len(pt):print(z,len(pt),len(hits(a,c)),pt.min(0).round(1),pt.max(0).round(1))