import bpy,sys,runpy,json
from pathlib import Path
from mathutils import Vector, Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'base.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda o:o.name)
bpy.context.window.scene=s
s.frame_set(701)
r=s.objects['RIG_FEMEND']
dg=bpy.context.evaluated_depsgraph_get()
B=r.pose.bones
def P(o):
 e=o.evaluated_get(dg);m=e.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 W=np.array(e.matrix_world);return 1000*(x.reshape(-1,3)@W[:3,:3].T+W[:3,3])
wing=[o for o in s.objects if o.type=='MESH' and o.parent_bone.startswith('V36-Wing')]

env=runpy.run_path(str(p.parent/'wind.py'))['config']()
sim=runpy.run_path(str(p/'sim.py'))

D=sim['acquire'](s,env)
print('capture done',flush=True)
summary={}
for tag,wp in [('normal',env['wind']),('still',lambda f:(0,0,0)),('gust',lambda f:(0,-7,0)if 1040<f<1080 else (0,0,0))]:
 u,d,coll=sim['simulate'](D,dict(env,wind=wp));mag=np.linalg.norm(d,axis=2)
 summary[tag]={'peak_mm':mag.max(axis=0).tolist(),'peaks_1080_1114_mm':mag[1080-701:1114-700].max(axis=0).tolist(),'num_contact_frames':len(coll),'first_contacts':list(coll.items())[:3]}
 if tag=='normal':
  data=json.loads((p/'wing_diagnostics.json').read_text('utf8'))
  assert np.allclose(u,data['angles_local_rad'],atol=1e-6)
  data['wind_mps']=[wp(f) for f in range(env['start'],env['end']+1)]
  data['angles_local_rad']=u.round(10).tolist()
  (p/'wing_diagnostics.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
 print(tag,summary[tag],flush=True)
sim['apply'](s,dict(env,cached=True))
(p/'stress.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')

