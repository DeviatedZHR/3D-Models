from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

s,o=load541('B1',out);a=[];b=[];c=[]
for i in range(172):
 s.frame_set(i);d=C.evaluated_depsgraph_get();a.append(b16.geom(o['0940'],d)[0]);b.append(b16.geom(o['Dress'],d)[0]);c.append(b16.geom(o['0937'],d)[0])
np.savez(T/'sealed'/'base.npz',coat=a,skirt=b,roll=c)
