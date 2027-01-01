"""Exhaustive BVH overlap of non-adjacent support triangles, no clothing or body input except the pose palette."""
import sys,json,hashlib,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
M=P.parent/'Motion'
if '--trial' in sys.argv:P=P/'Trial'
support=np.load(P/'support.npz')
x=support['pos'].astype(float);ids=support['ids'];w=support['weights'].astype(float);f=support['faces'];zone=support['region'][f]
pivot=np.array([j['pivot']for j in json.loads((M/'rig156.json').read_bytes())])
def check(X):
 tree=BVHTree.FromPolygons(X,f,all_triangles=True)
 hit=np.asarray(tree.overlap(tree),int).reshape(-1,2)
 ii,jj=hit[hit[:,0]<hit[:,1]].T
 adjacent=(f[ii,:,None]==f[jj,None,:]).any((1,2))
 ii=ii[~adjacent];jj=jj[~adjacent]
 groups=np.zeros((7,7),int)
 np.add.at(groups,tuple(np.sort(np.column_stack((zone[ii,0],zone[jj,0])),axis=1).T),1)
 return [len(ii),{str(a)+'-'+str(b):int(groups[a,b]) for a,b in zip(*np.where(groups>0))}]
out={'support_sha256':hashlib.sha256((P/'support.npz').read_bytes()).hexdigest(),'bind':check(x),'clips':{}}
delta=x[:,None]-pivot[ids]
for c in json.loads((M/'clips.json').read_bytes()):
 n=c['id'];stream=np.fromfile(M/(n+'.bin'),'<f4').astype(float).reshape(c['frames'],len(pivot),7)
 result=[]
 for a in stream:
  v=a[ids,:3];t=np.cross(v,delta)*2
  X=(w[:,:,None]*(delta+a[ids,3:4]*t+np.cross(v,t)+a[ids,4:])).sum(1)
  result.append(check(X.astype('f')))
 count=np.array([k[0]for k in result])
 out['clips'][n]=dict(frames=len(result),positive=int((count>0).sum()),peak=int(count.max()),at=int(count.argmax()),samples=result)
 print(n,len(result),int((count>0).sum()),count.max(),flush=True)
(P/'self_all.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
