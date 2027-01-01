from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,tree,hits,selfcheck
R=ROOT541;T=R/'Temp';s,o=load541('B1',out);b16.activate(s,171)
import ring541second as ring541
frames=np.load(T/'ring541timeline.npz')
orig=frames['ring'];skin=frames['p'];sf=frames['f']
formal='formal'in sys.argv
tag='formal' if formal else 'opt2'
if not formal:ring541.apply(s,o)
assert o['0845'].get('KS541_Ring')
rows=[];new=[];bodyerr=[]
for i in [171]+list(range(171)):
 s.frame_set(i);dg=C.evaluated_depsgraph_get();fv=[];ft=[]
 for k in ring541.ids:
  p,f=geom(o[k],dg);ft.append(f+sum(map(len,fv)));fv.append(p)
 p=np.vstack(fv);f=np.vstack(ft)
 if i==171:print('center',p.mean(0),np.max(np.abs((orig[171]-ring541.origin)@ring541.A+ring541.center-p)),flush=True)
 hv,hf=geom(o['0972'],dg)
 delta_body=float(np.max(np.abs(hv[frames['ids']]-skin[i])))
 assert delta_body<.0005,delta_body
 bodyerr.append(delta_body)
 bt=tree(hv,hf)
 old=hits(tree(orig[i],f),bt)
 after=hits(tree(p,f),bt)
 if i%30==0 or len(after):print('result',i,len(old),len(after),flush=True)
 rows.append([i,len(old),len(after)])
 new.append(p)
stamp=hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(T/f'ring541{tag}.npz',sha=stamp,p=np.roll(np.array(new),-1,axis=0),f=f,rows=np.array(sorted(rows)),max_hand_drift_mm=max(bodyerr))

