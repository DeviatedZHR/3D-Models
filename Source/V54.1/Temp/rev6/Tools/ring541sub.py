from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,tree,hits
R=ROOT541;T=R/'Temp';s,o=load541('B1',out);b16.activate(s,171)
stamp=hashlib.sha256(out.read_bytes()).hexdigest()
import ring541
frames=np.load(T/'ring541timeline.npz')
orig=frames['ring'];skin=frames['p'];sf=frames['f'];vids=frames['ids']
formal='formal'in sys.argv
tag='formal' if formal else 'trial'
if not formal:ring541.apply(s,o)
assert o['0845'].get('KS541_Ring')
rows=[]
for j in range(1369):
 s.frame_set(j//8,subframe=(j%8)*.125);dg=C.evaluated_depsgraph_get();fv=[];ft=[]
 for k in ring541.ids:
  p,f=geom(o[k],dg);ft.append(f+sum(map(len,fv)));fv.append(p)
 p=np.vstack(fv);f=np.vstack(ft)
 hv,hf=geom(o['0972'],dg)
 if not j%8:
  delta=float(np.max(np.abs(hv[vids]-skin[j//8])))
  assert delta<.0005,delta
 bt=tree(hv[vids],sf)
 after=hits(tree(p,f),bt)
 if j%160==0 or len(after):print('result',j/8,len(after),flush=True)
 rows.append([j/8,len(after)])
np.savez(T/f'ring541sub{tag}.npz',sha=stamp,rows=np.array(rows))
