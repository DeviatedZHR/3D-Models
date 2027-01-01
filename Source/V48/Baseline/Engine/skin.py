"""V44/V45 GLB rest palette and weights, zero original animation/morph at ingestion."""
from pathlib import Path
import gzip,json,numpy as np
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[1];assets=root/'Site/assets';out=assets/'lab'
meta=json.loads((assets/'full.json').read_bytes());rig=meta['rig']
bind=np.array([b['pivot'] for b in rig])
glb=gzip.decompress((assets/'character.glb.gz').read_bytes())
u32=lambda k:int.from_bytes(glb[k:k+4],'little')
g=json.loads(glb[20:20+u32(12)]);base=28+u32(12)
def offset(j):
 a=g['accessors'][j]
 return base+g['bufferViews'][a['bufferView']].get('byteOffset',0)+a.get('byteOffset',0)
pr=g['meshes'][0]['primitives'];start=offset(pr[0]['attributes']['POSITION'])
V=np.frombuffer(glb,np.uint8,36*meta['n'],start).reshape(-1,36)
xyz=V[:,:12].view('<f4').astype(float);ids=V[:,24:28].copy();w=V[:,28:].view('<u2')/65535.
def tri(k):
 a=g['accessors'][k]
 return np.frombuffer(glb,{5123:'<u2',5125:'<u4'}[a['componentType']],a['count'],offset(k))
I=np.concatenate([tri(p['indices']) for p in pr]).reshape(-1,3).astype(np.int32)
def key(k):return f'Game_{k:04d}'
def sel(k):
 a,n=meta['objs'][key(k)];return slice(a,a+n)
def tris(k):
 s=sel(k);return I[(I[:,0]>=s.start)&(I[:,0]<s.stop)]-s.start
def matrices(anim):
 r=Rotation.from_quat(anim[:,:,:4].reshape(-1,4)).as_matrix().reshape(*anim.shape[:2],3,3)
 return r,anim[:,:,4:].astype(float)
def skin(R,B,k,subset=None):
 s=sel(k);p=xyz[s];d=ids[s];a=w[s];result=0.
 if subset is not None:p,d,a=p[subset],d[subset],a[subset]
 for j in range(4):
  idx=d[:,j]
  result=result+a[None,:,j,None]*(np.einsum('fnab,nb->fna',R[:,idx],p-bind[idx])+B[:,idx])
 return result
def read(id):return np.fromfile(root/'Motion'/(id+'.bin'),'<f4').reshape(-1,156,7)
if __name__=='__main__':
 from collections import Counter
 print(meta['n'],I.shape)
 for k in [538,844,848,849,850,*range(935,959)]:
  s=sel(k);v=xyz[s];j=np.bincount(ids[s].ravel(),weights=w[s].ravel())
  print(k,len(v),v.min(0).round(3),v.max(0).round(3),' '.join('%s:%.2f'%(i,j[i]/len(v))for i in j.argsort()[::-1][:9] if j[i]>.009*len(v)))
 print(Counter(n[5:9] for n in meta['fitNames']))
