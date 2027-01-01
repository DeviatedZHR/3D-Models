"""Construct a new fitted front yoke and a narrow folded facing from the actual garment triangles."""
from pathlib import Path
import numpy as np,json,sys
from cross import *
from scipy.ndimage import gaussian_filter1d
def front(p,i,xx,zz):
 # project through triangles along the viewing direction. Record the support faces for re-fitting.
 f=F[i];w=p[i][f];xz=w[:,:,[0,2]]
 lo=xz.min(1);hi=xz.max(1)
 u,v,c=xz.transpose(1,0,2)
 ax,az=(u-c).T;bx,bz=(v-c).T;cx,cz=c.T
 det=ax*bz-az*bx
 sel=[];out=[]
 for x,z in zip(xx.flat,zz.flat):
  m=np.flatnonzero((lo[:,0]<=x)&(lo[:,1]<=z)&(hi[:,0]>=x)&(hi[:,1]>=z)&(abs(det)>1e-9))
  a=((x-cx[m])*bz[m]-(z-cz[m])*bx[m])/det[m]
  b=((z-cz[m])*ax[m]-(x-cx[m])*az[m])/det[m]
  r=np.column_stack([a,b,1-a-b])
  y=np.sum(r*w[m,:,1],axis=1)
  y[r.min(axis=1)<-1e-8]=1e5
  if not len(y) or min(y)>-15:raise ArithmeticError((i,x,z,min(y,default=None)))
  j=y.argmin();out.append(y[j]);sel.append([m[j],*r[j]])
 return np.array(out).reshape(xx.shape),np.array(sel)
def grid(name,i,x,z,offset,mat):
 y,links=front(p,i,x,z)
 y-=offset
 m,n=x.shape;xx=np.arange(x.size).reshape(m,n)[:-1,:-1].ravel()
 faces=np.column_stack([xx,xx+1,xx+n+1,xx+n])
 pts=np.stack([x,y,z],2).reshape(-1,3)
 data[name+'_p']=(pts*.001).astype('f');data[name+'_f']=faces.astype('i')
 data[name+'_target']=links;data[name+'_source']=np.array(i)
 data[name+'_m']=np.full(len(faces),mat,'i')
 return pts
def sash():
 # A low V follows the star on the right. The tails and the star stay on the original model.
 s=np.linspace(-1,1,63)[None,:]
 b=np.array([0,.025,.065,.11,.18,.28,.41,.50,.59,.72,.82,.89,.935,.975,1])[:,None]
 x=-5+64*s+1.7*b*s
 z=1111+13*np.sqrt(s*s+.02)+(46-9*s*s)*b
 grid('D3_Yoke',946,x,z,2.97+.8*np.sin(b*np.pi)**.33,5)
 m=data['D3_Yoke_m'].reshape(-1,s.size-1)
 m[[0,-1]]=7;m[[1,-2]]=8;m[6:8]=6;m[:,[6,7,-7,-8]]=7
 # Set a folded silver clasp in the fabric, leaving the larger original star visible.
 t=np.linspace(-1,1,13)[None,:];h=np.linspace(-1,1,15)[:,None]
 x=-13+t*(12.5-10*abs(h));z=1136+h*(18-5*abs(t))
 grid('D3_Clasp',946,x,z,4.5+4*(1-abs(t))*(1-abs(h)),8)
 m=data['D3_Clasp_m'].reshape(-1,12);m[2:-2,2:-2]=3;m[3:-3,4:-4]=7
def edge(side):
 zs=np.linspace(816,1238,142)
 xs=[]
 for z in zs:
  sec=section(p,940,z).reshape(-1,2)
  q=sec[(sec[:,1]<-35)&(side*sec[:,0]>1)]
  xs.append(np.min(side*q[:,0]))
 xs=np.asarray(xs)
 x=side*(xs[:,None]+np.array([4.0,4.8,6.0,7.2,8.0])[None,:])
 z=zs[:,None]+x*0
 name='D2_R' if side==1 else 'D2_L'
 if side<0:x=x[:,::-1]
 grid(name,940,x,z,np.array([.67,1.2,1.67,1.2,.67])[None,:],8)
 m=data[name+'_m'].reshape(-1,4);m[:,[0,3]]=5
if __name__=='__main__':
 data={};p=src("3");sash()
 p=src("2");edge(1);edge(-1)
 np.savez_compressed(T/'trims.npz',**data)
 print([k for k in data if k.endswith('_p')])
