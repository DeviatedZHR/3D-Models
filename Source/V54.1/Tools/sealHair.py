from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

s,o=load541('B1',out)
hair=o['0538'];arm=hair.modifiers[0].object;hk=hair.data.shape_keys
print('hair',hair.data.users,arm.name,hk.users,arm.animation_data.action if arm.animation_data else None)
print('weak',[(k.name,k.library_weak_reference.filepath)for k in list(B.objects)+list(B.meshes) if k.library_weak_reference][:2])
print('paths',collections.Counter(bpy.utils.blend_paths(absolute=True,packed=False)).most_common(5))
print('timeline',[(m.frame,m.name)for m in s.timeline_markers][:20])
print('all',list(o))
for label in ['0940','Dress','0973']:
 t=o[label]
 print(label, t.matrix_world, [m.name for m in t.modifiers][-6:])
 print('refd',[(x.name,n.name) for x in s.objects for m in x.modifiers if m.type=='NODES'for n in m.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs[0].default_value==t][:20])
print('bones',[i.name for i in arm.pose.bones][:50])
def scan():
 p,q,k,h=[],[],[],[]
 for i in [171,37,130,0,160]+list(range(1,171)):
  b16.activate(s,i)
  d=C.evaluated_depsgraph_get();a=arm.evaluated_get(d);b=a.pose.bones
  local=np.array((a.matrix_world@b['DEF-Head'].matrix).inverted())
  P=b16.geom(hair,d)[0]
  p.append(P@local[:3,:3].T+local[:3,3]*1000)
  k.append([x.value for x in hk.key_blocks][1:])
  q.append([np.array(b['DEF-Head'].matrix.inverted()@x.matrix)for x in b if x.name.startswith('Hair')])
  h.append(i)
  if len(h)<=5:print('f',i, np.abs(p[-1]-p[0]).max(),np.abs(q[-1]-np.array(q[0])).max(),np.round(k[-1],3),flush=True)
 np.savez(T/'sealHair.npz',v=np.array(p)[np.argsort(h)[-172:]] if 0 else np.array(p)[[h.index(j) for j in range(172)]],keys=np.array(k)[[h.index(j) for j in range(172)]],bones=np.array(q)[[h.index(j) for j in range(172)]])
scan()