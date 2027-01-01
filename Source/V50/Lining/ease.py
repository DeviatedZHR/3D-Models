"""V50 local ease at the inner yoke and high waist. Run on the pre-ease GLB only.
No animation clocks, pose names, global scaling or changes to body dimensions.
"""
from pathlib import Path
import sys
import numpy as np
folder=Path(__file__).resolve().parent
root=folder.parent
sys.path.insert(0,str(root/'Physics'/'engine'))
import skin
def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def read(k):return skin.xyz[skin.sel(k)]*1e3
def make():
    panels={}
    for k in (940,946):
        P=read(k);x,y,z=P.T
        U=np.abs(x)
        side=smooth(U,80,112)*smooth(z,942,980)*smooth(z,1049,1014)*smooth(np.abs(y+25),81,29)
        d=np.zeros_like(P)
        d[:,0]=np.sign(x)*side*(7.6 if k==946 else 5.4)
        d[:,1]=-side*smooth(y,-10,-49)*(2.6 if k==946 else 1.8)
        # 946 comes to an end inside the back of the old body. Ease only the
        # upper edge into the corridor between bodice and outer jacket.
        if k==946:
            rear=smooth(y,0,20)*smooth(z,1111,1148)*smooth(U,72,32)
            d[:,1]+=rear*11.4
            d[:,0]+=np.sign(x)*rear*smooth(U,5,39)*3.7
        panels['d'+str(k)]=(d/1e3).astype('f')
    P=read(947);x,y,z=P.T
    front=smooth(-y,0,13)*smooth(z,1310,1337)*smooth(z,1395,1381)
    back=smooth(y,33,56)*smooth(z,1320,1338)*smooth(z,1394,1381)
    d=np.zeros_like(P)
    # Rigid translation across the complete front cut-out (same vector).
    d[:,1]=back*3.1-front*2.2
    d[:,2]=back*1.3+front*2.9
    # Distribute only excess twist above the original V and below the neck.
    f=1-.84*front-.74*back
    # Bring the cut edge of the two triangular outward spurs back into the
    # halter's natural taper. 9 and 10 share a position across a UV split.
    for j in (9,10,49):
        d[j,0]=np.sign(x[j])*39.25-x[j]
    d[8]=np.array([-45.,87.2,1322.2])-P[8]
    # 975's sewn edge and all duplicate points are protected.
    anchors=np.load(folder/'lining.npz')['anchors']
    anchors=anchors[(anchors>=skin.sel(947).start)&(anchors<skin.sel(947).stop)]-skin.sel(947).start
    _,first,inv=np.unique(P,axis=0,return_index=True,return_inverse=True)
    pinned=np.isin(inv,inv[anchors])
    d[pinned]=0;f[pinned]=1
    d=d[first[inv]];f=f[first[inv]]
    ring=[289,294,297,298,299,302,303,306]
    assert np.ptp(d[ring],axis=0).max()<1e-8 and np.ptp(f[ring])<1e-8
    panels.update(d947=(d/1e3).astype('f'),f947=f.astype('f'))
    for k,v in panels.items():
        print(k,v.shape,float(v.min()),float(v.max()))
    np.savez_compressed(folder/'ease.npz',**panels)
if __name__=='__main__':make()

