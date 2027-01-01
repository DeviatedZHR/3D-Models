from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import roll541guard
s,o=load541('B1',out)
roll541guard.apply(s,o);C.view_layer.update()
m=o['0937'];g=m.modifiers[-1].node_group
print('in',[(n.name,list(x.name for x in n.inputs),list(x.name for x in n.outputs))for n in list(g.nodes)[:3]],flush=True)
g.links.new(g.nodes[2].outputs[0],g.nodes[-1].inputs[0])
m.update_tag();C.view_layer.update()
dg=C.evaluated_depsgraph_get()
p=b16.geom(m,dg)[0]
A=m.evaluated_get(dg).data
for j in range(4):
 a=A.attributes['KS541_edge_%s'%j]
 arr=np.array([x.vector[:]for x in a.data])
 print('attr',arr.shape,arr[:2],arr.min(0),arr.max(0))
 np.save(T/f'rollga{j}.npy',arr)
P=np.load(T/'rollPred.npy')[171]
print('diff',np.linalg.norm(p-P,axis=1).max())
for i in np.flatnonzero(np.linalg.norm(p-P,axis=1)>.05)[:14]:print(i,p[i],P[i])
