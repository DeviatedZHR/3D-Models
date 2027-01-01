from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from foldbase import *
sc,oo,src=trialF('Y5','source' in sys.argv)
for i in [145.5,157.5]:
 sc.frame_set(int(i),subframe=i%1);dg=C.evaluated_depsgraph_get();o=oo['0940']
 m=o.evaluated_get(dg).data
 v,t,idx=indexed(o,dg)
 for j in [2502,2503,2504,2505]:
  print(i,j,idx[j],m.attributes['foldmate'].data[idx[j]].value,m.attributes['foldlimit'].data[idx[j]].value,v[j].round(3),np.flatnonzero(idx==idx[j]))
 print('delta',np.max(abs(v-np.load(cacheF/'subcoat.npz')[str(int(8*i))+'v'])))
 print(o.modifiers[-1].name, o.evaluated_get(dg).modifiers[-1].node_group.nodes.get('Value').outputs[0].default_value)
