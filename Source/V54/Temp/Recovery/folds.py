import sys
from pathlib import Path
sys.path.insert(0,'D:/model/V53.5/Tools')
from hit535 import *
g=np.load('D:/model/V54/Temp/Recovery/dress.npz');p=g['p'];t=g['t'];i=g['idx']
p[[442,469,749]]-=np.array([-.84,1.09,0])
t=t[lens(p[t].mean(1)-[-115,70,1013])<80]
for sel in [[656],[656,561,451],[442,469],[749],[442,469,749],[656,498]]:
 for off in ([.5,-1.,0],[0.,0.,1.],[-1.,0.,0],[1.,0.,0],[0,0,-1]):
  for a in [.2,.5,.9,1.4,2.1]:
   b=p.copy();b[sel]+=a*np.array(off)
   if not len(selfcheck(tree(b,t),t)):
    print(sel,off,a,flush=True);break


