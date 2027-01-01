from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V53.9/Tools'))
from base539 import *
sc,oo,src=begin(p9,'W2')
print('head',k.head)
activate(sc,171)
dg=C.evaluated_depsgraph_get()
for n,o in oo.items():
 a,t=geom(o,dg); print(n,len(t),np.round(a.min(0)),np.round(a.max(0)),o.hide_get(),o.hide_render)
a=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
for f in [171,37,130,140,150,160,163]:
 activate(sc,f)
 print(f, [list(np.around(np.array(a.matrix_world@a.pose.bones[n].head)*1000)) for n in ['DEF-Chest','DEF-Thigh_1.L','DEF-Knee_1.L','DEF-Foot.L']])
