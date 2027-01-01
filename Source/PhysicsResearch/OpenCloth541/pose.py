"""Replace keyed samples by one relative measurement on the already skinned garment.
H in mm is invariant to translation and yaw, calibrated for upright B1. No frame input.
"""
import numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent/'Temp'
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
# (start, full, amplitude in mm, optional fade)
maps=[(122,147,5.64,None),(122,145,1.92,None),(110,130,1.39,None),(74,88,.47,(92,106))]
def drive(v):
 d=v[...,1476,2]-v[...,2048,2]
 return np.stack([smooth((d-a)/(b-a))*h*(1-smooth((d-e[0])/(e[1]-e[0])) if e else 1) for a,b,h,e in maps],axis=-1)
def displace(v,fields):
 return np.einsum('...i,ijk->...jk',drive(v),fields).astype('f')
if __name__=='__main__':
 d=dict(np.load(T/'fit.npz'));v=np.load(T/'out.npz')['p'];ids=d['ids'];x=d['features'][:,ids,:]
 np.savez(T/'pose.npz',delta=displace(v,x),ids=ids,coeff=drive(v),basis=x,start=0,end=171)
 print('peak',drive(v).max(0))