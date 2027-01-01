import numpy as np,json
from pathlib import Path
d=np.load("Temp/U1.npz");f=np.load("Temp/trisU1.npy",mmap_mode="r");p=np.load("Temp/filmU1.npy",mmap_mode="r")
names=d['ids'][d['part']]
def part(k):
 i=np.flatnonzero(names==k)
 return p[:,i[0]:i[-1]+1].astype('d'),f[0][(f[0,:,0]>=i[0]) & (f[0,:,0]<=i[-1])]-i[0]
u,a=part('0940');v,b=part('0943')
seam=json.loads(Path('../V52.12/Mapping/seams12.json').read_text('utf8'))['protect']['0940']
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core13 import B,P,rr,activate,ids,rigof
from sleeve12 import spin
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,0);ob=ids(sc);o=ob['0940'];arm=rigof(sc)
print([k.name for k in o.data.shape_keys.key_blocks])
for poly in o.data.polygons:
 if set(poly.vertices)&{196,205,192}: print(list(poly.vertices))
M=[];kset=[25,30,37,125,128,130,147,149,150]
for k in kset:
 activate(sc,k);M.append(spin(arm,o)[[205,196,192,191,190,152]])
 print(k,[(a.name,round(a.value,3)) for a in o.data.shape_keys.key_blocks if a.value>.01 and ('前伸'in a.name or '外展'in a.name or '抬臂'in a.name)])
np.save('Temp/collar13M.npy',np.array(M))
