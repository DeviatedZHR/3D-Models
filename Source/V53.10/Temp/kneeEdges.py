import sys,numpy as np
from pathlib import Path
p=np.load("V53.9/Temp/kneesweep.npz")
v0=p["v"][0]
f=np.load('V53.4/Temp/result.npz')['f']
t=f[(v0[f,2].min(1)>390)&(v0[f,2].max(1)<750)]
e=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0)
mag=lambda p:np.linalg.norm(p[...,e[:,0],:]-p[...,e[:,1],:],axis=-1)
L=mag(v0);e=e[L>0.025];L=mag(v0)
for name in ['W2',*sys.argv[1:]]:
 u=p if name=='W2' else np.load("V53.10/Temp/knee"+name+".npz")
 v=u['v']
 ratio=mag(v)/L
 print(name,ratio.max(),ratio.min(),e[ratio.max(0).argmax()],e[ratio.min(0).argmin()])
 print('p99',np.percentile(ratio[u['frames'].tolist().index(160)],[1,50,99]))
 print('lowest',v0[e[ratio.min(0).argmin()]])
 for j in [150,160]:
  a=v[u['frames'].tolist().index(j)]
  ids=[2152,2155,2157,2165,2199,2196,2194,2198,2514,2515,2512,2509,2506,2501,2496,2489,2481]
  ab=np.diff(a[ids][:,1:],axis=0)
  b=np.rad2deg(np.unwrap(np.arctan2(ab[:,1],ab[:,0])))
  print(j,b.round(1))

