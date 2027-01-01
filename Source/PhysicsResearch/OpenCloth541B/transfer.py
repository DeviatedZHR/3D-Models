"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=root/'B1-source.blend'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
names.update({u:'K2 / '+u+'.'for u in '0938 0939 0937 0943 0941 0942 0948 0949 0950 0952 0954 0958 0000 0009 0010'.split()})
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
objects['rim']=next(o for o in s.objects if '白裙折边'in o.name)
objects['facing']=next(o for o in s.objects if 'Facing'in o.name)
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]

import sys,json
sys.path.insert(0,str(root))
sys.path.insert(0,str(dest/'rwt'))
import robust_weight_transfer as rwt
rwt.register()
s.frame_set(171)
cfg=s.robust_weight_transfer_settings
print('BODY',[(i.type,i.name)for i in objects['body'].modifiers],[g.name for g in objects['body'].vertex_groups if not g.name.startswith('DEF')])
body=objects['body'].copy();body.data=objects['body'].data.copy();s.collection.objects.link(body)
main=next(m for m in body.modifiers if m.type=='ARMATURE')
for m in list(body.modifiers):
 if m!=main:body.modifiers.remove(m)
body.hide_render=True
cfg.source_object=body;cfg.use_modifier=False;cfg.use_deformed_source=False;cfg.use_deformed_target=False;cfg.apply_to_selected=False
cfg.smoothing_enable=True;cfg.smoothing_repeat=6;cfg.flip_vertex_normal=True
cfg.enforce_four_bone_limit=True;cfg.draw_matched=False
print('settings',[(x.identifier,str(getattr(cfg,x.identifier))) for x in cfg.bl_rna.properties if x.identifier!='rna_type'])
def matrix(o,keys):
 w=np.zeros((len(o.data.vertices),len(keys)),dtype='f');col={g.index:keys.index(g.name) for g in o.vertex_groups if g.name in keys}
 for v in o.data.vertices:
  for a in v.groups:
   if a.group in col:w[v.index,col[a.group]]=a.weight
 return w
for k in ['0938','0939','out']:
 o=objects[k]
 print(k,[x.name for x in o.vertex_groups],[(x.name,x.type)for x in o.modifiers][:12])
 keys=list(dict.fromkeys([g.name for g in o.vertex_groups]+[g.name for g in objects['body'].vertex_groups]))
 v=np.array([a.co[:]for a in o.data.vertices])*1000.
 w=matrix(o,keys)
 print('original',np.percentile(w.sum(1),[0,50,100]),v.min(0),v.max(0))
 results=dict(v=v,w=w,keys=keys)
 for mm in [12,28,50]:
  c=o.copy();c.data=o.data.copy();s.collection.objects.link(c);c.hide_viewport=False;c.hide_select=False;c.hide_set(False);c.modifiers.clear()
  bpy.ops.object.select_all(action='DESELECT');c.select_set(True);bpy.context.view_layer.objects.active=c
  bpy.context.view_layer.update()
  if mm==12:print('diagnostic',rwt.weighttransfer.available(),rwt.weighttransfer.load_error,bpy.context.object,bpy.context.mode)
  cfg.max_distance=mm/1000
  try:
   ret=bpy.ops.object.skin_weight_transfer()
   p=matrix(c,keys);print(k,mm,ret,np.percentile(p.sum(1),[0,50,100]),np.percentile(np.abs(p-w).sum(1),[0,50,95,100]),flush=True)
   if 'FINISHED'in ret:results['r'+str(mm)]=p
  except Exception as e:print('ERR',str(e)[:200])
  bpy.data.objects.remove(c,do_unlink=True)
 np.savez(dest/(k+'_rwt.npz'),**results)
rwt.unregister()