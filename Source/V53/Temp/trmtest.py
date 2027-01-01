from pathlib import Path
import sys, os
pth=Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(pth/'Tools'),str(pth.parent/'V52.16/Tools')]
from core16 import *
rr.load(P)
sc=next(s for s in B.scenes if s.get('trial')=='C3')
ob=ids(sc)
activate(sc,0)

import hits16
from mathutils.bvhtree import BVHTree
import json
ks=['0937','0948','0949','0950','0958']
others=['0943','0974','Pin','Metal','Seat','0938','0939','0940','0972','Dress','0954','0953','0952']
parts=ks+others
pairs=[(k,b) for j,k in enumerate(ks) for b in parts[j:]]
seam=json.loads((pth.parent/'V52.13/Mapping/seams13.json').read_bytes())['seams']
stop=sorted({i for key in ('0937_0943','0937_0974') for i,j in seam[key]})
def check(indices):
 res=[];taggas={}
 for fr in indices:
  activate(sc,fr);dg=C.evaluated_depsgraph_get()
  def tree(n):
   o=ob[n].evaluated_get(dg);m=o.data
   m.calc_loop_triangles()
   t=np.empty((len(m.loop_triangles),3),'i')
   m.loop_triangles.foreach_get('vertices',t.ravel())
   p=morph10.coords(m.vertices)*.001
   return p,t,BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
  geom={n:tree(n) for n in parts}
  state={}
  for k,b in pairs:
   p,f,bt=geom[k];q,g,ct=geom[b]
   ix=np.array(bt.overlap(ct),int).reshape(-1,2)
   if k==b:ix=ix[ix[:,0]<ix[:,1]]
   if not len(ix):continue
   u=p[f[ix[:,0]]];v=q[g[ix[:,1]]]
   d=u[:,:,None,:]-v[:,None,:,:]
   ix=ix[(d*d).sum(3).min((1,2))>4e-12]
   if not len(ix):continue
   state[k+'_'+b]=len(ix)
   for name,tri in [(k,f[ix[:,0]]),(b,g[ix[:,1]])]:
    if name in ks:taggas.setdefault(name,{}).setdefault(k+'_'+b,set()).update(map(int,tri.ravel()))
  res.append(state)
 return dict(frames=res,vertices={k:{m:sorted(i)for m,i in regs.items()}for k,regs in taggas.items()})
def summarize(vals):
 return {k:(sum(k in x for x in vals),max(x.get(k,0) for x in vals))for k in sorted(set().union(*(x.keys()for x in vals)))}

import trim53
result=trim53.apply(sc,ob);print(result,flush=True)
base=json.loads((pth/'Temp/trmbase.json').read_bytes())
idx=list(range(172))
d=check(idx)
print(summarize(d['frames']))
print({k:{q:len(v)for q,v in m.items()}for k,m in d['vertices'].items()})
loss=[(idx[i],k,base['frames'][idx[i]].get(k,0),v) for i,q in enumerate(d['frames'])for k,v in q.items()if v>base['frames'][idx[i]].get(k,0)]
print('worse',len(loss),loss[:20])
d.update(info=result,before=summarize(base['frames']),after=summarize(d['frames']),worse=loss,frames_tested=idx)
(pth/'Audit/trmP3.json').write_text(json.dumps(d))

rr.load(P)
sc=next(s for s in B.scenes if s.get('trial')=='C3')
ob=ids(sc)
activate(sc,0)

import trim53
result=trim53.apply(sc,ob,.55);print(result,flush=True)
base=json.loads((pth/'Temp/trmbase.json').read_bytes())
idx=list(range(172))
d=check(idx)
print(summarize(d['frames']))
print({k:{q:len(v)for q,v in m.items()}for k,m in d['vertices'].items()})
loss=[(idx[i],k,base['frames'][idx[i]].get(k,0),v) for i,q in enumerate(d['frames'])for k,v in q.items()if v>base['frames'][idx[i]].get(k,0)]
print('worse',len(loss),loss[:20])
d.update(info=result,before=summarize(base['frames']),after=summarize(d['frames']),worse=loss,frames_tested=idx)
(pth/'Audit/trmP2.json').write_text(json.dumps(d))

