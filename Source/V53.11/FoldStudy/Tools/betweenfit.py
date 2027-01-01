from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from foldbase import *
sc,oo,src=trialF('Y5')
data={}
for i in range(1,8):
 sc.frame_set(160,subframe=i/8);dg=C.evaluated_depsgraph_get()
 p,t=geom(oo['Dress'],dg);q,f=geom(oo['0973'],dg);a=hits(tree(p,t),tree(q,f))
 z=np.c_[t[a[:,0]],f[a[:,1]]+17646];print(i,z[:2],p[t[a[:,0]]].mean((0,1)),flush=True)
 data[str(i)+'ids']=z;data[str(i)+'P']=np.stack([np.vstack([p[ii[:3]],q[ii[3:]-17646]])for ii in z])
np.savez(cacheF/'extraPose.npz',**data)
