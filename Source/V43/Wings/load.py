from pathlib import Path
import numpy as np,json,gzip,sys,struct
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
D=Path(__file__).resolve().parent;A=D.parent/'Site/assets'
meta=json.loads((A/'model.json').read_text(encoding='utf8'))
f=gzip.decompress((A/'character.glb.gz').read_bytes());n=int.from_bytes(f[12:16],'little')
g=json.loads(f[20:20+n])
def a(i):
 ac=g['accessors'][i];v=g['bufferViews'][ac['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']];return np.ndarray((ac['count'],{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[ac['type']]),buffer=f,dtype=dt,offset=28+n+v.get('byteOffset',0)+ac.get('byteOffset',0),strides=(v.get('byteStride',np.dtype(dt).itemsize),np.dtype(dt).itemsize))
mesh=g['meshes'][0]
attrs=mesh['primitives'][0]['attributes']
P=a(attrs['POSITION']).astype(float);UV=a(attrs['TEXCOORD_0']).astype(float);UV[:,1]=1-UV[:,1];B=a(attrs['JOINTS_0'])
slots={}
for oi,(d,i)in enumerate(zip(meta['draw'],mesh['primitives'])):
 if d['kind']==9:
  slots[d['slot']]=(oi,a(i['indices']).reshape(-1,3).astype(int))
def edges(F):
 return np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
def rows(F,weld=0):
 I=np.unique(F); V=P[I]
 if weld:
  vv,inv=np.unique(np.rint(V*1e6),axis=0,return_inverse=True)
 else:inv=np.arange(len(I))
 ff=inv[np.searchsorted(I,F)]
 e=edges(ff)
 gr=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(max(inv)+1,)*2)
 n,l=connected_components(gr,directed=False)
 return [F[l[ff[:,0]]==k] for k in range(n)]
