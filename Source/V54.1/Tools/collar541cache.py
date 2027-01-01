from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
here541=Path(__file__).resolve().parents[1];temp541=here541/'Temp'
sys.path.insert(0,str(here541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(here541/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((here541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='A1')
b16.activate(s,171)
o=b16.ids(s)
dg=bpy.context.evaluated_depsgraph_get()

m=o['0937'];a=m.data.attributes.new('testindex','FLOAT','POINT')
a.data.foreach_set('value',np.arange(len(m.data.vertices),dtype='f'))
m.data.update();m.update_tag()
q={};stack={}
for j in range(172):
 s.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 for k in ('0937','0972','0943','Facing'):
  p,f=b16.geom(o[k],dg)
  stack.setdefault(k,[]).append(p)
  if j==171:q[k+'f']=f
 skin=o['0972'].evaluated_get(dg).data;nn=np.empty(len(skin.vertices)*3,'f');skin.vertices.foreach_get('normal',nn);stack.setdefault('n',[]).append(nn.reshape(-1,3))
 if j==171:
  attr=m.evaluated_get(dg).data.attributes['testindex'];q['index']=np.array([a.value for a in attr.data])
 if j%30==0:print('frame',j,flush=True)
np.savez(temp541/'collarraw.npz',**q,**stack)

