"""In-memory inspection of the left and right palms on the independent CMU seat and rise trials.
Use the main inspection's precomputed, index-identical hand-region mask. No control is edited.
"""
from pathlib import Path
import numpy as np,bpy,json,hashlib
from mathutils.bvhtree import BVHTree
hbase=Path(__file__).resolve().parent
def sample(s,n,a,b,tag):
 if n not in ('sit32','rise32'):return
 old=s.frame_current;path=hbase/'frozen396/zone_ref.npy';zones=np.load(path)
 def find(prefix):return next(o for o in s.objects if o.name.startswith(prefix))
 O=[find('手掌与前臂.'+h)for h in 'LR']+[find(q)for q in ('31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝')]
 dg=bpy.context.evaluated_depsgraph_get()
 def geom(i):
  e=O[i].evaluated_get(dg);M=np.array(e.matrix_world);X=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',X.ravel())
  return (X@M[:3,:3].T+M[:3,3])*1000
 def tri(i):
  e=O[i].evaluated_get(dg);X=np.empty((len(e.data.loop_triangles),3),'i');e.data.loop_triangles.foreach_get('vertices',X.ravel());return X
 s.frame_set(a)
 valid=[np.flatnonzero(z<7) for z in zones]
 classes=[z[ids]for z,ids in zip(zones,valid)]
 assert all(len(geom(i))==len(zones[i])for i in (0,1))
 F=np.vstack([tri(i)+sum(len(geom(q))for q in range(2,i))for i in (2,3,4)]).tolist()
 out={}
 for f in sorted(set(range(a,b+1,3))|{b}):
  s.frame_set(f);clothes=np.vstack([geom(i) for i in (2,3,4)])
  T=BVHTree.FromPolygons(clothes.tolist(),F,all_triangles=True)
  row={}
  for i,l in enumerate('LR'):
   dist=np.array([T.find_nearest(v)[3]for v in geom(i)[valid[i]].tolist()])
   row[l]=[]
   for j in range(7):
    rel=dist[classes[i]==j]
    row[l].append([*np.percentile(rel,[0,10,50]).round(4).tolist(),round(float(np.mean(rel<3)),5),round(float(np.mean(rel<5)),5)])
  out[f]=row
 state=dict(clip=n,version=tag,mask_sha=hashlib.sha256(path.read_bytes()).hexdigest(),
  regions=['heel','center','thumb','index','middle','ring','pinky'],metrics=['min_mm','p10_mm','median_mm','fraction_lt3','fraction_lt5'],sampled=out)
 (hbase/('support_'+tag+'_'+n+'.json')).write_text(json.dumps(state,separators=(',',':')),'utf8')
 print('support',n,tag,len(out),flush=True);s.frame_set(old)
