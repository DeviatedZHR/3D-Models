from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
old=next((T/'rev2').glob('*.blend'))
assert hashlib.sha256(old.read_bytes()).hexdigest().startswith('e2fcb140')
s,o=load541('B1',old)
X=np.zeros_like(np.load(T/'rollPred.npy'))
for j in range(172):
 s.frame_set(j);X[j]=b16.geom(o['0937'],C.evaluated_depsgraph_get())[0]
np.save(T/'rollFinalBaseline.npy',X)
print('deviation',np.abs(X-np.load(T/'rollPred.npy')).max())
