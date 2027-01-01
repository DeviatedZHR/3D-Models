"""Rebuild exact pairs, weld representation duplicates for geodesics and tailor both cap facings.
Run with the split input GLB, never using spatial nearest-neighbour transfers across layers."""
import sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Physics'))
from engine.skin import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
def sm(x):
 x=x.clip(0,1)
 return x*x*(3.-2*x)
def write(p,x):
 p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def globid(k,index):return sel(k).start+np.array(index)
# Trace each actual opening in border edges of the position-welded union. L and R differ.
# a,b are the two chains, indexed in the same direction. The final inboard return
# travels along the collar hem and touches the coat only on R.
panels=[
 (globid(938,[4,9,16,20,28,30,37,38,40,47]),globid(937,[327,324,328,330,334,336,341,345,911,914])),
 (globid(939,[868,870,875,878,882,886,890,894,898,899]),np.r_[globid(940,[199,197]),globid(937,[41,37,34,32,29,24,19,14,9,6,8])])]
def arc(a,b,side):
 # Matched strip plus front/back darts keep the actual irregular edge vertices.
 if side==0:
  steps='B'+'AB'*7+'AAB'
 else:
  steps='BBAAB'+'AB'*6+'AB'+'BB'
 assert steps.count('A')==len(a)-1 and steps.count('B')==len(b)-1,steps
 i=j=0;faces=[]
 for st in steps:
  x,y=i,len(a)+j
  if st=='A':i+=1;f=[x,y,x+1]
  else:j+=1;f=[x,y,y+1]
  faces.append(f if side==0 else f[::-1])
 return np.asarray(faces)
def make():
 new=bytearray(glb)
 v=np.frombuffer(new,'u1',36*meta['n'],start).reshape(-1,36)
 split=np.load(R/'Rig/Blender/split.npz')
 parts={}
 loc943=xyz[sel(943)]
 anchor,first,inv=np.unique(loc943,axis=0,return_index=True,return_inverse=True)
 tree=cKDTree(anchor)
 rows=[];profiles={};pairs=[]
 for k,num in [(937,43),(938,33),(939,35),(940,92)]:
  p=xyz[sel(k)]
  q,idx,m=np.unique(p,axis=0,return_index=True,return_inverse=True)
  d,z=tree.query(q)
  stitched=np.flatnonzero(d<1e-7)
  assert len(stitched)==num
  edge=[i for a,b in panels for i in np.r_[a,b] if sel(k).start<=i<sel(k).stop]
  seeds=np.unique(np.r_[stitched,m[np.asarray(edge)-sel(k).start]])
  f=m[tris(k)]
  E=np.unique(np.sort(np.r_[f[:,0:2],f[:,1:],f[:,[2,0]]],axis=1),axis=0)
  lengths=np.linalg.norm(q[E[:,0]]-q[E[:,1]],axis=1)
  g=coo_matrix((lengths,(E[:,0],E[:,1])),shape=(len(q),len(q))).tocsr()
  ds=dijkstra(g,directed=False,indices=seeds,min_only=True)[m]
  width={937:.024,938:.112,939:.112,940:.032}[k]
  # A smooth release in surface arclength. Stable across material and UV boundaries.
  gain=sm(ds/width)
  profiles[str(k)]=gain.astype('f')
  profiles[str(k)+'_mm']=np.minimum(ds*1000,10000).astype('f')
  for node in stitched:
   slave=np.flatnonzero(m==node);master=np.flatnonzero(inv==z[node])
   sl=globid(k,slave);ma=globid(943,master)
   assert np.array_equal(xyz[sl[0]],xyz[ma[0]])
   v[sl,24:]=v[ma[0],24:]
   pairs.extend([[int(i),int(ma[0])] for i in sl])
   rows.append(dict(piece=k,local=slave.tolist(),strip=master.tolist(),mm=(q[node]*1000).round(5).tolist()))
  parts[str(k)]={'unique':num,'global_splits':int(sum(d[m]<1e-7)),'protected':int(sum(gain==0)),'transition':int(sum((gain>0)&(gain<1))),'free':int(sum(gain==1)),'release_mm':round(width*1000)}
 # 943 uses independently split normals. Keep identical weights, no attribute collapse.
 np.savez(R/'Rig/ease50.npz',**profiles)
 write(R/'Rig/seams50.json',dict(revision=50,strip=943,parts=parts,rows=rows,pairs=pairs))
 print(parts)
 f=[];u=[]
 for side,(a,b) in enumerate(panels):
  f.extend(arc(a,b,side)+len(u));u.extend(np.r_[a,b])
 f=np.array(f,dtype='i');u=np.array(u,dtype='i')
 tri=xyz[u[f]]
 cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 print('Facings (mm2)',np.round(np.linalg.norm(cross,axis=1)*500000,2),cross.sum(0))
 np.savez(R/'Tailor/facing.npz',pos=xyz[u].astype('f'),ids=v[u,24:28],weights=v[u,28:].copy().view('<u2')/65535.,faces=f,anchors=u)
 h=hashlib.sha256(new).hexdigest()
 (assets/'character-static.glb.gz').write_bytes(gzip.compress(new,6,mtime=0))
 for f in ['static-model.json','static-full.json']:
  meta2=json.loads((assets/f).read_bytes());meta2['assetHash']=h;write(assets/f,meta2)
if __name__=='__main__':make()

