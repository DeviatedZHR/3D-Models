import sys,bpy,json,numpy as np
from pathlib import Path
R15=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R15/'Tools'),str(R15.parent/'V53.14/Tools')]
from b14 import *
from inner15 import apply
sc,oo,_=get14('B1');activate(sc,171);apply(sc,oo)
arr=[]
for j in range(172):
 activate(sc,j);q,tt=geom(oo['Dress'],C.evaluated_depsgraph_get());arr.append(q)
 if j%40==0:print('f',j,flush=True)
np.savez(R15/'Temp/innerC1.npz',p=np.array(arr,'f'),f=tt)

