from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1]
for k in 'Dress 0940 0938 0939 0935 0936 0941 0942 0948 0949 0950'.split():
 d=np.load(R/'Temp'/f'cloth_{k}.npz')
 chart=np.load(R/'Temp'/f'clothUV_{k}.npz')
 pitch=.62 if k=='Dress' else (.81 if k in ('0940','0938','0939','0941','0942') else (.50 if k in ('0948','0949','0950')else .595))
 f=d['idx'];pts=d['p'][d['li']][f]
 p=pts[:,1:]-pts[:,0:1];n=np.cross(p[:,0],p[:,1]);area=np.linalg.norm(n,axis=1);n/=area[:,None]
 def tu(uv):
  l=uv[f];delta=l[:,1:]-l[:,0:1]
  e=(np.linalg.inv(delta)@p)[:,0]
  return e/np.linalg.norm(e,axis=1)[:,None]
 uv=chart['uv'];flow=np.load(R/'Temp'/f'clothDir_{k}.npy')
 a,b=tu(uv),tu(flow)
 # Rotation from merged atlas tangent to the periodic grain tangent.
 cos=(a*b).sum(1);sin=(np.cross(a,b)*n).sum(1)
 x=np.bincount(f.ravel(),(cos*area).repeat(3));y=np.bincount(f.ravel(),(sin*area).repeat(3))
 direction=np.arctan2(y,x)
 # normalize equivalent chart coordinate, compatible with existing scale node
 out=np.c_[flow*(float(chart['ppm'])/float(chart['res'])),np.zeros(len(uv))]
 np.savez(R/'Temp'/f'clothFlow_{k}.npz',angle=direction.astype('f'),attribute=out.astype('f'))

