from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
V=D.parent
V50=V.parent/'V50'
sys.path.insert(0,str(V50/'Blender'))
from sew50 import *
from compose import install_actions
K=[937,938,939,940,943,946,947,974,975]
BN=[b['name'] for b in read(root/'Rig/rig156.json')]
cfg=read(root/'Rig/cloth50.json')
def mapper(k):
 return np.asarray(cfg['mapping'][str(k)],dtype=int) if str(k) in cfg['mapping'] else np.arange({974:43,975:1722}[k])
def additional(s,role,k):
 out=[part(s,role,k)]
 if role=='master' and k<974:
  out.append(bpy.data.objects[('50' if k==943 else '47')+' · 运行索引 · Game_%04d'%k])
 return out

data={}
for role in ['game','master']:
 s=load(models/(role+'.blend'))
 s.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 for k in K:
  for i,o in enumerate(additional(s,role,k)):
   for key,ob in [("base",o),("eval",o.evaluated_get(dg))]:
    xyz=np.empty((len(ob.data.vertices),3),'f')
    ob.data.vertices.foreach_get('co',xyz.ravel())
    if role=='game':
     data[(k,key)]=xyz;mm=np.zeros(len(xyz))
    else:mm=np.linalg.norm(xyz-data[(k,key)],axis=1)*1e3
    if role=='master':print('D',k,i,key,round(np.mean(mm),3),round(np.max(mm),3),xyz[0],data[(k,key)][0])
 print('PART',role,s.render.engine)
 print('CONTROL',read(motion/(role+'-bindings.json'))['control'])

