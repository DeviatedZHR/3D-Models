from pathlib import Path
import numpy as np,sys
T=Path(__file__).resolve().parents[1]/'Temp';R=T.parent
Q=np.load(T/'wireBase.npz');D=np.load(R/'Tools/cuff541.npz')
x=np.load(T/('wireD'+sys.argv[1]+'.npy'));a0,a1,b0,b1=Q['0939'][D['0942anchors']]
unit=lambda x:x/np.linalg.norm(x)
a=unit(a1-a0);b=b1-b0;z=unit(np.cross(a,b));b=unit(np.cross(z,a));B=np.array([a,b,z])
mask=D['0956mix']==0
uv=(x-a0)@B.T
assert np.max(np.abs(uv[~mask]-D['0956warp'][~mask]))<.001
old=Q['0956'];f=Q['0956f'];f=f[mask[f].all(1)]
norm=lambda x:np.linalg.norm(x,axis=-1)
E=lambda y:norm(y[f]-np.roll(y[f],1,1))
ratio=E(x)/E(old)
print('range',ratio.min(),ratio.max())
np.savez(R/'Tools/wireFinish.npz',pick=np.where(mask)[0],offset=(uv[mask]*.001).astype('f'),old=old[mask],solved=x[mask],strain=ratio,controls=D['0942anchors'])

