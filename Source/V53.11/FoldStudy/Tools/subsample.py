from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from foldbase import *
sc,oo,src=trialF('Y5','source'in sys.argv)
D={}
for j in range(143*8,170*8+1):
 f=j/8;sc.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
 v,t,_=indexed(oo['0940'],dg)
 w=oo['0940'].evaluated_get(dg).modifiers[-1].node_group.nodes.get('Value').outputs[0].default_value
 h=selfcheck(tree(v,t),t)
 if len(h):
  t0,t1=t[h[:,0]],t[h[:,1]]
  good=np.linalg.norm(v[t0][:,:,None]-v[t1][:,None],axis=3).min((1,2))>.0005
  if good.any():print(f,len(h),t0[good][:1],t1[good][:1],v[t0[good]].mean((0,1)).round(),w,flush=True)
 D[str(j)+'v']=v;D[str(j)+'t']=t;D[str(j)+'a']=w
np.savez(cacheF/'subcoat.npz',**D)
