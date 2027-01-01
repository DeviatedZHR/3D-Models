from pathlib import Path
import sys,bpy,numpy as np
p=Path(__file__).resolve().parent
for tag in ['fit','FullRaw']:
 bpy.ops.wm.open_mainfile(filepath=str(p/(tag+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 for n in ['Game_0010','Game_0946']:
  o=s.objects[n];sk=o.data.shape_keys
  a=sk.animation_data
  for fc in list(a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves)[:5]:
   pts=fc.keyframe_points;v=np.array([k.co[:] for k in pts])
   print(tag,n,fc.data_path,len(v),v.min(0),v.max(0),fc.evaluate(750),fc.evaluate(1000))
 for t in [750,1000,1082]:
  s.frame_set(t);g=bpy.context.evaluated_depsgraph_get();D={}
  for o in s.objects:
   if not o.name.startswith('Game_'):continue
   e=o.evaluated_get(g);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());W=np.array(e.matrix_world)
   D[o.name]=a@W[:3,:3].T+W[:3,3]
  np.savez(p/('test'+tag+str(t)+'.npz'),**D)
  if tag!='fit':
   base=np.load(p/('testfit'+str(t)+'.npz'));print('peak mm',t,sorted([(round(np.linalg.norm(x-base[n],axis=1).max()*1000,3),n)for n,x in D.items()],reverse=True)[:10])

