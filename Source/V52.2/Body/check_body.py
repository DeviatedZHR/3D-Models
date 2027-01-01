"""Run with Blender to check E2/F1, F2 and F3 against one another and the unaltered S2 jacket."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from make import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def nearest(T,p):
 d=np.array([T.find_nearest(Vector(x))[3] for x in p]);i=d.argmin()
 return [round(float(d[i]),4),p[i].round(3).tolist(),list(round(float(j),3) for j in T.find_nearest(Vector(p[i]))[0])]
def hits(T,U=None):
 if U is not None:return len(T.overlap(U))
 return len([(i,j)for i,j in T.overlap(T)if i<j and not set(F[i])&set(F[j])])
coords={int(k[-4:]):v.astype(float)*1000 for k,v in dict(np.load(root/'V52.1/Shoulder/S2.npz')).items()}
coords[940]=np.load(root/'V52.1/Tailor/outer.npz')['coat'].astype(float)*1000
tri={int(k):v for k,v in dict(np.load(faces)).items()if k.isnumeric()}
# Static mesh overlap between the body and all nearby retained meshes, excluding the legacy pieces.
S2={i:tree(p,tri[i]) for i,p in coords.items() if i not in [944,945,946,947,951,972,975] and p[:,2].max()>1160.}
result={}
directed=np.stack((F.ravel(),np.roll(F,1,axis=1).ravel()),axis=-1)
edges,counts=np.unique(np.sort(directed,axis=1),axis=0,return_counts=True)
assert np.all(counts==2) and len(np.unique(directed,axis=0))==len(directed)
assert len(edges)==54951 and len(np.unique(F))==len(P)
spec=json.loads((D/'geometry.json').read_bytes())
prior={}
for name in ['F1','F2','F3']:
 assert sha(D/(name+'.npz'))==spec[name]['sha256']
 arr=np.load(D/(name+'.npz'))['Game_0972']
 assert np.array_equal((warp(P,name)*.001).astype(Q.dtype),arr)
 p=arr.astype(float)*1000
 x,y,z=p.T
 moved=np.any(np.load(D/'F3.npz')['Game_0972']!=Q,axis=1)
 t=tree(p,F)
 counts={str(k):set(pairs) for k,u in S2.items() if (pairs:=t.overlap(u))}
 if name=='F1':prior=counts
 assert prior==counts
 on={k:len(v)for k,v in counts.items()}
 old=result.get('F1',{}).get('body_contact_counts',{})
 report=dict(self_hits=hits(t),body_contact_counts=on,new_objects=sorted(set(on)-set(old)) if name!='F1' else [],head_triangle_pairs_unchanged=prior==counts,watched_meshes=len(S2),edges=len(edges),vertex_count=len(P),triangles=len(F),body_sha256=spec[name]['sha256'])
 print(name,report)
 assert report['self_hits']==0
 if name!='F1':assert not report['new_objects']
 for label,region in {'changed_area':moved,'chest':moved&(y<-52)&(z<1310),'collar':moved&(z>1330)&(y<8.),'back':moved&(z>1260)&(y>50)}.items():
  local=report[label]={}
  for i in [937,938,939,940,943,974]:
   local[str(i)]=nearest(S2[i],p[region])
  print(' ',label,' '.join(str(j)+'='+str(v[0])for j,v in local.items()))
 if name!='F1':
  for i in on:
   assert on[i]<=old[i]
 result[name]=report
(D/'static.json').write_text(json.dumps(result,indent=2),'utf8')

