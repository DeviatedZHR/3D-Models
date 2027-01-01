from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(FR/'Tools'))
sys.path.insert(0,str(FR/'Temp'))
s,o,src=get5311('Y3')

import importlib
rl=importlib.import_module(sys.argv[-1])
if 'orig'not in sys.argv:rl.apply(s,o,src)
activate(s,0);dg=C.evaluated_depsgraph_get()
pr=[(n,*geom(o[n],dg)) for n in ['Dress','0940','0953']]
np.savez(FR/'Temp'/'rqrest.npz',**{n+'v':v for n,v,t in pr},**{n+'t':t for n,v,t in pr})

out={}
for i in range(144,171):
 activate(s,i);dg=C.evaluated_depsgraph_get()
 p,t=geom(o['Dress'],dg)
 u=np.load(FR.parent/'Temp/Y3.npy',mmap_mode='r')[i,:len(k.lab)][k.lab=='Dress']
 out[str(i)]=np.max(abs(u[:,1]-p[:,1]))
np.savez(FR/'Temp/rqgain.npz',**out)
print(out)