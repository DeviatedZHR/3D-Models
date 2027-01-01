from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(FR/'Tools'))
s,o,src=get5311('Y3')

activate(s,160);dg=C.evaluated_depsgraph_get()
print('id list',list(o),flush=True)
for n in ['Dress','0940','0001','0610','0612','0613','0635','0658','0953']:
 ob=o[n];e=ob.evaluated_get(dg)
 print(n,ob.name,len(ob.data.vertices),len(e.data.vertices),[[m.name,m.type]for m in ob.modifiers],flush=True)
 if n=='0940':
  print(list(e.data.attributes.keys()))
  for a in e.data.attributes:
   if a.name=='map536':
    ix=np.empty(len(e.data.loops),'i');e.data.loops.foreach_get('vertex_index',ix)
    src2=np.empty(len(e.data.loops),'i');a.data.foreach_get('value',src2)
    print('map',np.unique(ix).size,np.unique(src2).size,np.unique(src2)[:10])
 print('matrix',np.array(e.matrix_world).round(4),flush=True)
print('hip',np.array(src.matrix_world@src.pose.bones['左足D'].head)*1000)

