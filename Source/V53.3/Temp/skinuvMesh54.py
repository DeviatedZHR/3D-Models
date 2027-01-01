import bpy,numpy as np,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('Tools').resolve()))
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(Path('Temp/all5.blend').resolve()))
sc=next(x for x in bpy.data.scenes if x.get('trial')=='S1')
bpy.context.window.scene=sc;sc.frame_set(0)
o=next(x for x in sc.objects if x.name.endswith(' / 0972'))
bpy.context.view_layer.objects.active=o
o.select_set(True)

objects={o.name.split(' / ')[-1]:o for o in sc.objects}
for k in ['Dress','0973','0937','0938','0939','0940','0941','0942','白裙折边']:
 if k not in objects:continue
 a=objects[k]; m=a.data;m.calc_loop_triangles()
 f=np.array([e.vertices[:] for e in m.loop_triangles]); p=np.array([v.co[:]for v in m.vertices])*1.e3
 print('G',k, 'xyz',p.min(0),p.max(0),'mod',[(mo.type,mo.name)for mo in a.modifiers], 'UV',[ (l.name,l.active,l.active_render) for l in m.uv_layers])
 print('xyz surface stats',np.percentile(np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1),[0,.5,50,99.5,100]))
 nb=[[] for i in range(len(p))]
 for e in m.edges:
  i,j=e.vertices
  nb[i].append(j);nb[j].append(i)
 all=set(range(len(p)));cc=[]
 while all:
  root=all.pop();li=[root]
  for i in li:
   for j in nb[i]:
    if j in all:all.remove(j);li.append(j)
  cc.append(li)
 print('parts',len(cc))
 for li in sorted(cc,key=len,reverse=True)[:8]:
  print(len(li), np.round(p[li].min(0)),np.round(p[li].max(0)))
 print('mat',m.materials[0].name)
 for n in m.materials[0].node_tree.nodes:
  if n.type in ['EMISSION','MIX_SHADER','BUMP','UVMAP']:
   print(n.type, getattr(n,'uv_map',''),[(i.name,str(i.default_value[:]) if hasattr(i.default_value,'__len__') else str(i.default_value))for i in n.inputs if not i.is_linked and hasattr(i,'default_value')])

