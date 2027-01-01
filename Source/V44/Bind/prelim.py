import bpy,json,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
prev=p.parents[1]/'V43'
def arr(m):
 v=np.empty((len(m.vertices),3),'f')
 m.vertices.foreach_get('co',v.ravel())
 return v
def world(ob):
 e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.asarray(e.matrix_world)
 return arr(e.data)@M[:3,:3].T+M[:3,3]
master={};game={}
for role in ['游戏运行版','制作母版']:
 G='游戏' in role
 bpy.ops.wm.open_mainfile(filepath=str(next(prev.glob('*'+role+'.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith(('01','40')))
 s.frame_set(1)
 acc=game if G else master
 for ob in sorted(s.objects,key=lambda o:o.name):
  if ob.type!='MESH' or not (('Game_09' in ob.name or ob.name=='Game_0559') if G else ob.name.startswith(('31','肩颈'))):continue
  x=arr(ob.data);y=world(ob)
  acc[ob.name]={'basis':len(x),'evaluated':len(y),'modifiers':[m.name+'_'+m.type for m in ob.modifiers],'matrix':np.array(ob.matrix_world).tolist(),'bb':(np.r_[x.min(0),x.max(0)]*1000).round(1).tolist(),'evalbb':(np.r_[y.min(0),y.max(0)]*1000).round(1).tolist(),'materials':[m.name for m in ob.data.materials if m],'indices':[list(t.vertices)for t in ob.data.polygons]}
  print(ob.name,len(x),len(y),acc[ob.name]['modifiers'],np.round(np.r_[y.min(0),y.max(0)]*1000),flush=True)
  if ob.name=='Game_0947':
   me=ob.data
   for i in [89,90,193]:
    f=me.polygons[i]
    print(i,list(f.vertices),x[list(f.vertices)]*1000,f.normal)
    print([(i,[ob.vertex_groups[k.group].name for k in me.vertices[i].groups])for i in f.vertices])
   np.savez(p/'collar-base.npz',p=x,i=np.array([a.vertices[:]for a in me.loop_triangles]))
 (p/f'pre{"game" if G else "master"}.json').write_text(json.dumps(acc,ensure_ascii=False),'utf8')

