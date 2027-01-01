from pathlib import Path
import sys,os
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
R=Path(__file__).resolve().parents[1];U=R/'Temp';B=R.parent/'V53.5'
sys.path.insert(0,str(B/'Tools'))
import kit535 as k
r=k.ramp
def calf(p):
 x,y,z=p.T;xx=abs(x)
 h=[150,180,215,250,290,320,360,391,420,447,470,493,521,551]
 def prof(a):return PchipInterpolator(h,a)(z.clip(h[0],h[-1]))
 center=prof([76,77,80,83,87.5,89.4,93,94,95,94,93,90,85,81])
 shift=prof([0,.35,1.15,3.9,7.5,9.8,11.6,11.7,11.15,10.1,7.8,4.3,1.75,0])
 sx=prof([0,.013,.073,.137,.167,.168,.147,.113,.097,.092,.075,.035,.008,0])
 sy=prof([0,.003,.041,.06,.075,.074,.061,.042,.044,.042,.033,.017,0,0])
 return np.c_[-np.sign(x)*(shift+sx*(xx-center)),-sy*(y-28),z*0]
def shrink(p):
 x,y,z=p.T;X=abs(x)
 def at(h,m):return PchipInterpolator(h,m)(z.clip(min(h),max(h)))
 h=[568,625,695,758,808,850,885,925,965,1000,1045,1088,1120]
 inset=at(h,[0,2.9,8.8,12.8,14.4,14.6,13.5,10.4,7.0,4.6,3.7,1.0,0])
 maxx=at(h,[124,132,149,165,171,174,172,163,150,140,125,102,93])
 # Scale the outer and inner thigh normals independently of the pelvic center.
 yback=at(h,[0,1.7,3.2,4.6,6.7,9.3,12.6,15.8,10.6,3.6,0,0,0])
 yfront=at(h,[0,1.2,2.2,2.5,2.7,3.3,4.6,5.0,6.3,6.1,3.2,1,0])
 u=r(210-X,0,32)
 move=-(X/maxx)*inset
 move+=r(z,632,787)*r(917-z,0,59)*r(X,0,12)*(1-X/maxx)*4.0
 dy=-(yback*r(y,-23,93)-yfront*r(-y,-18,89))*u
 dx=u*move
 gain=at([1125,1180,1210,1234,1254,1274,1298,1325,1346],[0,1.6,6.4,14.6,17.4,16,10,3,0])*r(-y,27,146)*r(139-X,0,40)
 dy+=gain;dx-=r(-y,-18,76)*r(126-X,0,28)*r(z,1142,1241)*r(1332-z,0,71)*.042*X
 return np.c_[np.sign(x)*dx,dy,z*0]
if __name__=='__main__':
 p=k.body();off=shrink(p)+calf(p);rg=np.load(k.U/'rig.npz');b=np.load(k.U/'bones.npz')
 T=np.einsum('ij,ijkm->ikm',rg['ws'],b['M'][0,rg['idx'],:3,:3])
 pb=rg['p_bind']+np.load(k.U/'body.npy')-k.q+np.linalg.solve(T,off[...,None])[:,:,0]
 np.save(U/'pbind536.npy',pb);np.save(U/'body536.npy',p+off)
 print('changed',sum(k.lens(off)>0),off.min(0),off.max(0))
