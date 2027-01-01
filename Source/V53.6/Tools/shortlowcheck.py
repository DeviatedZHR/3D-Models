import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from shortlow import *
from mathutils.bvhtree import BVHTree
pb=fullp()
def bvh(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def run(fn,frames):
 q=np.load(U/(fn+'.npz'));g,ix,w=q['p'],q['idx'],q['ws']
 valid=(p[f,2]>790).all(1)&(p[f,2]<1110).all(1)&(np.abs(p[f,0])<222).all(1)
 tf=f[valid]
 res=[];stats=[]
 for k in frames:
  a=pose(pb,ir,wr,k);c=pose(g,ix,w,k)
  A=bvh(a,f);C=bvh(c,u)
  bs.activate(sc,k);dg=bs.C.evaluated_depsgraph_get()
  dv,df=bs.geom(obs['Dress'],dg)
  dress_hits=len(bvh(dv,df).overlap(C))
  pairs=np.asarray(A.overlap(C),int).reshape(-1,2)
  ip=np.asarray(C.overlap(C),int).reshape(-1,2)
  hits=ip[(ip[:,0]<ip[:,1])&(u[ip[:,0],:,None]!=u[ip[:,1],None,:]).all((1,2))]
  ratio=lengths(c)/lengths(g)
  record=dict(frame=k,dress_pairs=dress_hits,body_pairs=len(pairs),self_pairs=len(hits),ratio_min=float(np.min(ratio)),ratio_median=float(np.median(ratio)),ratio_p99=float(np.percentile(ratio,99)),ratio_max=float(np.max(ratio)))
  if k in (0,140,150,160):
   record['closest_vertex_to_skin_mm']=min(A.find_nearest(w)[3] for w in c.tolist())
   print(record,flush=True)
  if len(pairs):
   ips=np.unique(u[pairs[:,1]]);stats.append((k,len(pairs),g[ips].min(0).round().astype(int).tolist(),g[ips].max(0).round().astype(int).tolist()))
  res.append(record)
 report=dict(dress_pairs_sum=sum(i['dress_pairs']for i in res),frames=len(res),self_pairs_sum=sum(i['self_pairs'] for i in res),
             body_pairs_sum=sum(i['body_pairs'] for i in res),max_edge_ratio=max(i['ratio_max'] for i in res),
             max_p99_ratio=max(i['ratio_p99'] for i in res),frame_stats=res)
 print({k:v for k,v in report.items() if k!='frame_stats'},flush=True)
 print('sample',stats[:2],stats[-2:])
 (U.parent/'Audit'/'shortlow.json').write_text(json.dumps(report,indent=2),encoding='utf8')
import base536 as bs
sc,t1,obs=bs.start();bs.modify(sc,obs,extra=False)
main=True
run('shortlow',range(172) if main else [0,*range(130,172)])
