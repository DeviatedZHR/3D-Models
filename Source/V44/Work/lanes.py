"""Align pigment lines by integrating a cross-strand vector field, with strong along-hair regularisation."""
from model import *
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve
x0=27761;x1=48431
raw=gzip.decompress((dst/'surface.gz').read_bytes())
flow=np.frombuffer(raw[:m['n']*4],np.uint8).reshape(-1,4)[x0:x1,:3]/127.5-1.
pos=P[x0:x1,:3]*1000
n=N[x0:x1]
s=np.cross(n,flow)
s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-8)
F=np.vstack([sets[a] for a in (47,48,49)]).astype(int)-x0
assert F.min()>=0 and F.max()<len(n)
edges=np.unique(np.sort(np.stack([F.ravel(),np.roll(F,1,axis=1).ravel()],1),axis=1),axis=0)
a,b=edges.T
D=pos[b]-pos[a];length=np.maximum(np.linalg.norm(D,axis=1),.27)
target=((s[b]+s[a])*.5*D).sum(1)
strength=(1+.85*(1-np.minimum(1,abs(target)/length)))/np.sqrt(length)
A=sp.coo_matrix((np.r_[-strength,strength],(np.tile(np.arange(len(a)),2),np.r_[a,b])),shape=(len(a),len(n))).tocsr()
x=spsolve(A.T@A+1e-6*sp.eye(len(n)),A.T@(strength*target))
assert np.isfinite(x).all()
print('flow',np.percentile(x,[0,50,100]))
lanes=np.clip(np.rint(128*x),-32767,32767).astype('<i2')
(dst/'surface.gz').write_bytes(gzip.compress(raw[:m['n']*4]+lanes.tobytes(),mtime=0))


