"""Diagnostic only. Replay the unmodified V39.6 main-seat layer on the second CMU performance.
No active frame IDs, no per-subject coefficient or lookup edits. Reuse final pressure cache after verifying its upstream hand samples.
"""
from pathlib import Path
import sys,runpy,numpy as np,bpy,json,hashlib
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;h=p.parent/'held';frozen=h/'frozen396'
def mod(name,folder=frozen):return runpy.run_path(str(folder/(name+'.py')))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
data=mod('measure',h);s=data['open_scene']('sit32');a,b=data['clips']['sit32'];frames=range(a,b+1)
result={'span':[a,b],'dependencies':{f.name:sha(f)for f in (p/'seat.py',p/'seat_soft.py',p/'rescue.py',p/'sit32_newy.npz',p/'zone_ref.npy')}}
for file in ['solve.py','sample.py','final.py']:assert sha(frozen/'palm'/file)==sha(p/file)
mod('shoulder/final')['apply'](s,a,b)
s.frame_set(a);bpy.context.view_layer.update()
sample=mod('palm/sample')['capture'](s,a,b)
ctrl=mod('palm/solve')['solve'](sample)[0]
mod('palm/final')['anim'](s,a,ctrl)
res=mod('rescue',p)['apply'](s,a,b)
assert res['changes']=={int(k):v for k,v in json.loads((p/'follow_sit32.json').read_text())['changes'].items()}
result['rescue']=res
print('rescue OK, gate',np.max(ctrl[:,:,7],axis=0),flush=True)
mod('apply')['install'](s,p/'sit32_newy.npz')
s.frame_set(a);bpy.context.view_layer.update()
q=mod('seat',p)['solve'](s,a,b,ctrl)
soft=mod('seat_soft',p)['conservative'](q)
np.savez(p/'sit32_lap_only.npz',q=soft,gate=ctrl[:,:,7])
result['gate']=ctrl[:,:,7].round(8).tolist()
result['delta']=soft.round(8).tolist()
print('pose delta',np.abs(soft).max(),flush=True)
O=[next(o for o in s.objects if o.name.startswith(k))for k in ('手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝')]
s.frame_set(a);dg=bpy.context.evaluated_depsgraph_get();B=s.objects['RIG_FEMEND'].pose.bones
zones=np.load(p/'zone_ref.npy')
def V(k):
 e=O[k].evaluated_get(dg);wt=np.array(e.matrix_world);x=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',x.ravel());return 1000*(x@wt[:3,:3].T+wt[:3,3])
def F(k):
 e=O[k].evaluated_get(dg);t=e.data.loop_triangles;arr=np.empty((len(t),3),'i');t.foreach_get('vertices',arr.ravel());return arr.tolist()
faces=[F(i)for i in range(7)]
samp=np.load(p/'sit32_newx.npz');X=samp['X'];N=samp['N'];T=samp['T']
def measure(label):
 out=[];maxd=0.
 for t in frames:
  s.frame_set(t);Y=[V(k)for k in range(7)];tree=[BVHTree.FromPolygons(v.tolist(),tri,all_triangles=True)for v,tri in zip(Y,faces)]
  d={'frame':t,'mutual':len(tree[0].overlap(tree[1]))}
  for i,letter in enumerate('LR'):
   if label=='before':
    l=15+i;maxd=max(maxd,np.max(np.linalg.norm(Y[i][::13]-X[t-a+1,N[l]:N[l+1]],axis=1)))
   ids=np.where(zones[i]<7)[0];z=zones[i][ids];pts=Y[i][ids].tolist()
   g=np.array([[v.find_nearest(pt)[3]for pt in pts]for v in tree[4:]]).min(0)
   wr=np.array(B['Wrist.'+letter].matrix)
   d[letter]=dict(palm_down=round(float(wr[2,0]*(1-2*i)),6),gap=np.round([[np.min(g[z==k]),np.percentile(g[z==k],10),np.mean(g[z==k]<5)]for k in range(7)],4).tolist(),hits=[len(tree[i].overlap(tr))for tr in tree[2:]])
  out.append(d)
  if t%10==0:print(label,t,round(maxd,5),flush=True)
 if label=='before':
  result['warmstart_max_mm']=round(float(maxd),7)
  assert maxd<.006,maxd
 return out
result['before']=measure('before')
mod('palm/final')['anim'](s,a,soft)
result['after']=measure('after')
(p/'seat32.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
print('audit complete',flush=True)
