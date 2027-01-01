import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
p=Path(__file__).resolve().parent
d=np.load(p/'Frames/tiecost.npz')
cost=d['cost'];v=d['v'];count=d['count']
w=d['w']
dist=np.sum((v[:,None]-v[None])**2,axis=2)*1e6
step=cost[0]
paths=[]
for layer in cost[1:]:
 value=step[:,None]+dist*3.5
 paths.append(value.argmin(0));step=value.min(0)+layer
j=0;seq=[j]
for path in paths[::-1]:
 j=path[j];seq.insert(0,j)
raw=v[seq]
a=np.zeros((673,3),'f')
a[1053-701:1067-701]=raw
a=gaussian_filter1d(a,1.05,axis=0)*1.35
print(np.rint(raw*1000),np.rint(a[1053-701:1067-701]*1000))
np.save(p/'tie.npy',a[:,None]*w[None,:,None])
