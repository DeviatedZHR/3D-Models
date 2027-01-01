from pathlib import Path
import sys
R11=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R11/'Tools'),str(R11.parent/'V53.10/Tools')]
from base5310 import *
U11=R11/'Temp';A11=R11/'Audit'
sc,oo,src=begin(p10,'X1')
activate(sc,171);dg=C.evaluated_depsgraph_get()
for lab in ['0937','0943','0940','0938','0972','Dress']:
 o=oo[lab];v,f=geom(o,dg)
 print(lab,o.name,o.matrix_world,[(m.type,m.name)for m in o.modifiers if m.show_viewport],len(o.data.vertices),len(v),len(f),v.min(0),v.max(0),list(o.keys()),o.data.materials[0].name)
 np.savez(U11/('shoulder'+lab+'.npz'),v=v,f=f)
 vc=np.where((abs(v[:,0])>72)&(abs(v[:,0])<162)&(abs(v[:,1])<75)&(v[:,2]>1310))[0]
 if lab=='0937':
  print(v[:15],f[:18],[(g.name,g.index)for g in o.vertex_groups][:15])
  print(o.data.uv_layers.keys())
 
