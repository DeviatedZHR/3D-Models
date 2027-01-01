from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

from sealFinish import *
s,o=make()
for i in [37,24,32,43,50,54]:
 b16.activate(s,i);dg=C.evaluated_depsgraph_get()
 a=b16.geom(o['0943'],dg);b=b16.geom(o['0937'],dg)
 d=np.load(T/f'sealClash{37}.npz')
 print('frame',i,[(m.name,[n.inputs[0].default_value.name for n in m.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs[0].default_value])for m in o['0943'].modifiers if m.type=='NODES'] if i==37 else '')
 if i==37:
  pts=a[0]-d['0943']
  for z in np.where(np.linalg.norm(pts,axis=1)>.001)[0]:
   print(z,d['0943'][z].round(2),pts[z].round(3),np.linalg.norm(d['0937']-d['0943'][z],axis=1).min().round(4))
