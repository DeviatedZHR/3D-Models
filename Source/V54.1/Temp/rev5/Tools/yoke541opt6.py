from pathlib import Path
import sys,json,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R.parent/'V53.16';sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
sys.path.insert(0,str(R.parent/'V53.14/Tools'))
from tailor14 import b,bt,bn,L,loops,field
d=np.load(A/'Tools/inner16.npz');s=np.load(A/'Temp/D1_dress.npz')
p=d['base'];f=s['f'];Q=s['p'];si=d['si'];sw=d['sw']
ang=np.deg2rad(148)
def xy(q):
 x,y,z=(q-np.array([69,26,1319])).T
 return np.array([821+(x*np.cos(ang)+y*np.sin(ang))*531/237,242-z*531/237]).T
q=next(t for t in loops(f)if len(t)>200 and np.mean(p[t,0])>0)
jj=np.argmin(p[q,2]);q=np.roll(q,126-jj)
nd=np.load(T/'yoke541final.npz');v=nd['base'];ff=np.vstack([f,nd['ff']]);ns=nd['si'];nw=nd['sw'];ng=nd['gap']
from cutmesh16 import k
w=np.load(A/'Temp/D1.npy',mmap_mode='r')[:,len(k.v):len(k.v)+len(k.q)]

from scipy.optimize import minimize
from scipy.spatial import cKDTree

def refine(ids):
 q=ids
 V=(w[:,ns[q]]*nw[None,q,:,None]).sum(2)
 dx=V-np.roll(V,1,axis=1);dy=np.roll(dx,-1,axis=1);an=np.degrees(np.arccos(np.clip((dx*dy).sum(-1)/L(dx)/L(dy),-1,1)))
 valid=(an.max(0)>8.5)
 if not valid.any():return
 js=np.flatnonzero(np.any([np.roll(valid,i) for i in range(-3,4)],axis=0))
 valid_faces=ff[np.any(np.isin(ff,q[js]),1)]
 n=np.cross(v[valid_faces[:,1]]-v[valid_faces[:,0]],v[valid_faces[:,2]]-v[valid_faces[:,0]])
 n=n/(n*n).sum(1)[:,None]
 frames=np.unique([0,15,20,34,37,80,130,135,150,171])
 I,J=np.nonzero(nw[q[js],1:]>0);I=js[I];J+=1
 r=ns[q].copy();ww=nw[q].copy()
 vbase=(b[r]+bn[r]*ng[q,None,None])
 framebas=w[frames][:,r].astype(float)
 framebas+=ng[q][None,:,None,None]*bn[r][None]
 vec=framebas[:,I,J]-framebas[:,I,0]
 svec=vbase[I,J]-vbase[I,0]
 scale=np.maximum(.01,np.minimum(L(v[q[I]]-v[np.roll(q,1)[I]]),L(v[q[I]]-v[np.roll(q,-1)[I]])))
 scale/=L(svec)
 u=v.copy();wt=ww.copy()
 orgle=L(v[q]-np.roll(v[q],1,0))
 def obj(x):
  wt[:]=ww;wt[I,J]+=x*scale;np.add.at(wt[:,0],I,-x*scale)
  u[q]=(vbase*wt[:,:,None]).sum(1)
  z=(framebas*wt[None,:,:,None]).sum(2)
  l=z-np.roll(z,1,1);le=np.maximum(L(l),1.e-8);unit=l/le[:,:,None];dr=unit-np.roll(unit,1,1)
  dist=L(dr);err=np.maximum(dist-.138,0)
  mx=np.maximum(dist-.365,0);sq=.001;msq=np.sqrt(sq+err**2);loss=.002*np.sum(msq)+.5*np.sum(mx**2);wf=np.where(np.isin(frames,[37,171]),15.,1.)[:,None];smooth=.5+.5*np.tanh((dist-.176)/.014);loss+=.00004*np.sum(smooth*wf);mul=dr*((.00004*2*wf*smooth*(1-smooth)/.014+.002*err/msq+mx)/np.maximum(dist,.001))[:,:,None]
  dg=mul-np.roll(mul,-1,1);dl=(dg-(dg*unit).sum(-1)[...,None]*unit)/le[:,:,None]
  grad=dl-np.roll(dl,-1,1)
  dx=(grad[:,I]*vec).sum((0,2))
  xj=np.flatnonzero(frames==37)[0]
  D=np.array([[np.sign(v[q[0],0])*np.cos(ang),np.sin(ang),0.],[0.,0.,-1.]])
  pts=(z[xj]-[np.sign(v[q[0],0])*69,26,1319])@D.T
  px,py=pts.T*531/237+[ [821],[242] ]
  target=332.-.0064*(px-716.)**2
  errp=(py-target)*np.clip(1-(np.maximum(0,abs(px-716.)-30.)/25.)**2,0,1)*valid*(v[q,2]<1286)
  kap=.000003
  loss+=.5*kap*(errp**2).sum()
  gp=np.stack([.0128*(px-716.)*errp,errp],1)*kap*531/237
  dp=pts-np.roll(pts,1,axis=0);le2=np.maximum(L(dp),.05);eu=dp/le2[:,None];bend=eu-np.roll(eu,1,axis=0)
  bad=bend*valid[:,None]
  mu=.00004
  loss+=.5*mu*(bad**2).sum()
  h=bad-np.roll(bad,-1,axis=0)
  e=(h-(h*eu).sum(1)[:,None]*eu)/le2[:,None]
  gp+=mu*(e-np.roll(e,-1,axis=0))
  dx+=((gp@D)[I]*vec[xj]).sum(1)
  dif=u[q]-np.roll(u[q],1,0);ll=L(dif);rt=ll/orgle
  dl=np.minimum(rt-.78,0)+np.maximum(rt-1.25,0)
  dd=.12*dl[:,None]*dif/np.maximum(ll*orgle,1.e-8)[:,None]
  loss+=.06*(dl*dl).sum()
  dx+=((dd-np.roll(dd,-1,axis=0))[I]*svec).sum(1)
  a,c1,c2=u[valid_faces].transpose(1,0,2)
  ratio=(np.cross(c1-a,c2-a)*n).sum(1)
  de=np.minimum(ratio-.62,0)
  loss+=1.5*(de*de).sum()
  gd=np.zeros_like(v)
  for j,z in enumerate([c1-c2,c2-a,a-c1]):
   np.add.at(gd,valid_faces[:,j],np.cross(z,n)*(3*de)[:,None])
  dx+=(gd[q[I]]*svec).sum(1)
  zz=np.minimum(wt[:,0],0)
  dx-=zz[I]*1000;loss+=500*(zz**2).sum()
  return loss+.00002*(x*x).sum(),dx*scale+.00004*x
 res=minimize(obj,np.zeros(len(I)),jac=True,method='L-BFGS-B',bounds=np.stack([-ww[I,J]/scale,(1-ww[I,J])/scale],1),options={'maxiter':1450,'ftol':1.e-12})
 print(res.fun,res.nit)
 obj(res.x);wt=np.maximum(wt,0);wt/=wt.sum(1)[:,None]
 u[q]=(vbase*wt[:,:,None]).sum(1)
 a,c1,c2=u[valid_faces].transpose(1,0,2);print('area',np.min((np.cross(c1-a,c2-a)*n).sum(1)))
 v[q]=u[q];nw[q]=wt
for q in loops(ff):
 if len(q)>200:refine(q)
frontal=np.load(A/'Temp/D1_extra.npz')['p'][171,:429]
data=dict(nd);data.update(si=ns,sw=nw,base=v,frontal=frontal)
np.savez(T/'yoke541opt6.npz',**data)
