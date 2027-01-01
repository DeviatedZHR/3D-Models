from pathlib import Path
import bpy,json,sys,time,numpy as np
p=Path(__file__).resolve().parent
r=p.parents[1]
ids=[10,12,422,423]
nam={10:'S_actor_endminf_face_01_lod0',12:'轮廓 · 下颌描边',422:'眼睫 · 13 .R',423:'眼睫 · 13 .L'}
controls=['gazeX','gazeY','blink','smile','joy','surprise','puzzled','focus','aa','ee','oh']
raw=['gazeX','gazeY','left','down','blink','half','smile','joy','surprise','puzzled','focus','aa','ee','oh','closedJoy']
named=['LookRight','LookUp','LookLeft','LookDown','Blink','LidArc','Smile','Joy','Surprise','Doubt','Focus','Aa','Ee','Oh','HappyLid']
def read(glob,game=False,src=r):
 f=next(src.glob(glob))
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01','40')))
 s.frame_set(1)
 o={k:s.objects['Game_%04d'%k if game else nam[k]] for k in ids if ('Game_%04d'%k if game else nam[k]) in s.objects}
 return s,o,s.objects.get('37 · 表情与视线')
def xyz(data):
 a=np.empty(len(data)*3,'f');data.foreach_get('co',a);return a.reshape(-1,3)
def world(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh()
 try:
  x=xyz(m.vertices);w=np.asarray(e.matrix_world,'f')
  return x@w[:3,:3].T+w[:3,3]
 finally:e.to_mesh_clear()
def step(s,c):
 if c:c.update_tag()
 s.frame_set(1);bpy.context.view_layer.update()
def setctrl(s,c,opts):
 for k in controls:c[k]=float(opts.get(k,0.))
 step(s,c)
def cases():
 for key in ['Base']+raw:
  opt={k:1.0 for k in controls if k==key or key=='closedJoy' and k in ['blink','joy']}
  if key=='left':opt['gazeX']=-1.
  if key=='down':opt['gazeY']=-1.
  if key=='half':opt['blink']=.5
  yield key,opt

for key,glob,game in [('G','*V40-游戏运行版.blend',True),('V34','*v34-*.blend',False),('A','*V40-制作母版.blend',False)]:
 s,o,c=read(glob,game)
 print(key,s.name,s.frame_current, {k:len(o[k].data.vertices)for k in o},flush=True)
 print('ctrl',list(c.items())if c else None,flush=True)
 g=o[10]
 print('mods',[(m.type,m.show_viewport)for m in g.modifiers],flush=True)
 print('keys',[(k.name,round(k.value,4))for k in g.data.shape_keys.key_blocks],flush=True)
 print('mat',[(i,k.name)for i,k in enumerate(g.data.materials)],flush=True)
 if g.data.shape_keys.animation_data:print('drv',[(d.data_path,d.driver.expression)for d in g.data.shape_keys.animation_data.drivers if any(t in d.data_path for t in ['眨','上','眼','睫'])],flush=True)
 print('coord',g.matrix_world,flush=True)
 np.savez(p/(key+'.npz'),**{str(k):world(q)for k,q in o.items()})
 if game:
  mesh=g.data;gdata={'keys':{str(k):[t.name for t in q.data.shape_keys.key_blocks]for k,q in o.items()}}
  (p/'gdata.json').write_text(json.dumps(gdata))
  np.savez(p/'mesh.npz',co=xyz(mesh.vertices),**{str(k):np.array([t.vertices[:] for t in mesh.loop_triangles if t.material_index==k])for k in range(len(mesh.materials))})
 if key=='A':
  c.animation_data_clear();c['lidRest']=0.
  for key0,args in cases():
   setctrl(s,c,args)
   np.savez(p/('new_'+key0+'.npz'),**{str(k):world(q)for k,q in o.items()})
  print('new shapes ready',flush=True)

