from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]
T=D/'Temp'; U=D.parent/'V51'/'Temp'
tri=np.load(T/'tri.npz')
def src(key):
 target=U if key in ('O','A','B','C') else T
 with np.load(target/('fit-'+key+'.npz'))as z:return {int(n[-4:]):z[n].astype(float)*1000 for n in z.files}
F={int(i):tri[i] for i in tri.files if i.isnumeric()}
def section(ps,i,z):
 p=ps[i]; f=F[i]; a=p[f];m=(a[:,:,2].min(1)<=z)&(a[:,:,2].max(1)>z);a=a[m]
 b=np.roll(a,-1,axis=1);c=(a[:,:,2]<=z)!=(b[:,:,2]<=z)
 x=a[c];y=b[c];return (x[:,:2]+((z-x[:,2])/(y[:,2]-x[:,2]))[:,None]*(y[:,:2]-x[:,:2])).reshape(-1,2,2)
def ray(sec,ang=0,org=(0,0)):
 # 0 front, 90 left, 180 back
 t=np.deg2rad(ang);vec=np.array([np.sin(t),-np.cos(t)]);axis=np.array([-vec[1],vec[0]])
 a,b=(sec-np.array(org)).transpose(1,0,2)
 dl=a@axis;dr=b@axis
 k=(dl<=0)!=(dr<=0);p=(a[k]+(dl[k]/(dl[k]-dr[k]))[:,None]*(b[k]-a[k]))@vec
 return np.unique(np.round(p[p>0],2))
