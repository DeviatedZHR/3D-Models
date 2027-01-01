import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
import coat536
sc,t,obs=start();modify(sc,obs,extra=False)
o=obs['0940']
print('mods',[(m.name,m.show_viewport) for m in o.modifiers],flush=True)
ls=coat536.configure(o)
we=o.modifiers.new('V53.6 · 接缝焊合','WELD');we.merge_threshold=5.e-7;we.mode='ALL'
o.modifiers.move(len(o.modifiers)-1,5)
fs=[0,171,25,30,37,70,85,130,136,138,140,150,159,160,161,162,163,164]
for f in fs:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 skin=tree(*geom(obs['0972'],dg));dress=tree(*geom(obs['Dress'],dg));ms=[]
 for steps,amt,scale,hand in [(1,0.,1,1),(2,.6,1.03,1.05),(3,.82,1.14,1.1),(4,1.,1.23,1.18),(6,1.,1.45,1.45),(8,1.,1.55,1.6),(4,.98,1.04,1.05),(10,1.,1.,1.2),(4,1.,.85,0)]:
  for j,(b,m,q) in enumerate(ls):
   b.inputs['Iterations'].default_value=steps;m.inputs[0].default_value=amt;q.inputs['Scale'].default_value=hand if j==2 else scale
  C.view_layer.update();v,t=geom(o,C.evaluated_depsgraph_get());g=tree(v,t)
  pairs=selfcheck(g,t)
  if len(pairs):
   l,h=t[pairs[:,0]],t[pairs[:,1]];pairs=pairs[np.linalg.norm(v[l[:,:,None]]-v[h[:,None,:]],axis=3).min((1,2))>.0005]
  ms.append('/'.join(str(i) for i in [len(pairs),len(hits(skin,g)),len(hits(dress,g))]))
 print('chk',f,*ms,flush=True)
