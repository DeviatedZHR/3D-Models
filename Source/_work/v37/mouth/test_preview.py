import bpy,numpy as np,sys,runpy,json
from pathlib import Path
p=Path(__file__).resolve().parent
v=p.parents[1]/'v36'
bpy.ops.wm.open_mainfile(filepath=str(v/'master.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(1)
o=s.objects['S_actor_endminf_face_01_lod0']
R=s.objects['RIG_FEMEND_HEAD']
a=runpy.run_path(str(p/'apply.py'))
ctrl=bpy.data.objects.new('mouthctrl',None);s.collection.objects.link(ctrl)
for k in a['KEYS']:ctrl[k]=0.
print(a['apply'](s,ctrl))
for m in o.modifiers:
    if m.type=='SUBSURF':m.show_viewport=False
r={}
for l in ('neutral',*a['KEYS']):
    for k in a['KEYS']:ctrl[k]=float(k==l)
    ctrl.update_tag();bpy.context.view_layer.update()
    eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r[l]=np.array([(eo.matrix_world@v.co)[:] for v in eo.data.vertices])*1000
np.savez(p/'test_preview.npz',**r)
