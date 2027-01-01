from pathlib import Path
import numpy as np,sys,os
R=Path(__file__).resolve().parents[1];U=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
from ctx538 import *
ns=['0940','0938','0939','0943','0937']
ang=np.deg2rad(39.)
T=np.array([[np.cos(ang),np.sin(ang),0.],[0.,0.,-1.],[np.sin(ang),-np.cos(ang),0]])
def proj(p):return (p-[0,-60,1270])@T.T*848/770+[424,327,0]
def openedge(b):
 E=np.vstack([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);u,idx,l=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
 return E[idx[l==1]]

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
import seam539,json
s,o,src=begin(p8,'W1')
seam539.apply(s,o,src)
for f in [0,35,37,160,171]:
 activate(s,f)
 dg=C.evaluated_depsgraph_get()
 print(f,[(n,indexed(o[n],dg)[0].shape)for n in ('0940','0939')],flush=True)
rays=seam539.ray_test(s,o)
assert rays==json.loads((seam539.R9/'Audit/seam539rays.json').read_text())['after'];print(rays)

