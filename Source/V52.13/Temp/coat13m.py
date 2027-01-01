import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'))
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)
for i in [0,1,13,85,126,130,*range(133,147),150,155,160,167]:
 activate(sc,i);bs=rigof(sc).pose.bones
 print(i,np.round([bs['DEF-Thigh_1.'+s].matrix_basis.to_euler('XYZ').x for s in 'LR'],3),np.round(np.array(bs['DEF-Wrist.L'].head)*1000,0))

