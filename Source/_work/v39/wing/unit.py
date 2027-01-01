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

import time
env['end']=701
D=sim['acquire'](s,env)
# Isolated collider challenge. Keep the same rest-pose attachment and shape, move only the left wrist obstacle in solver input.
def cycle(dx):
 cfg=dict(env,start=701,end=844,wind=lambda f:(0.,0.,0.))
 data=dict(D)
 data['anchors']=np.repeat(D['anchors'],144,axis=0)
 data['capsules']=np.repeat(D['capsules'],144,axis=0)
 ramp=lambda a,b:np.minimum(1.,np.maximum(0.,(np.arange(144)-a)/(b-a)))
 fade=lambda z:z*z*(3.-2.*z)
 travel=(fade(ramp(10,33))-fade(ramp(54,74)))*dx
 data['capsules'][:,1,1,1]+=travel
 u,d,coll=sim['simulate'](data,cfg)
 mag=np.linalg.norm(d,axis=2)
 # Check against same capsule via a discrete nearest point after solve
 def min_margin(angles):
  vals=[]
  for i in range(len(travel)):
   cap=data['capsules'][i,1]; a,b,r=cap
   sup=D['parts'][0]@sim['matrix'](angles[i])[0].T@data['anchors'][i,0,:3,:3].T+data['anchors'][i,0,:3,3]
   t=np.clip((sup-a)@(b-a)/np.dot(b-a,b-a),0.,1.)
   vals.append(np.min(np.linalg.norm(sup-a-t[:,None]*(b-a),axis=1)-r[0]-t*(r[1]-r[0])-.004))
  return min(vals)*1000
 result=dict(probe_travel_mm=dx*1000,active_frames=len(coll),gap_without_response_mm=min_margin(np.zeros_like(u)),gap_with_response_mm=min_margin(u),max_offset_mm=mag.max(axis=0).tolist(),rest_mm=mag[-1].tolist())
 print(result,flush=True)
 return result
a=[cycle(dx) for dx in [0,.08,.10,.12,.14,.16,.18]]
(p/'contact_unit.json').write_text(json.dumps(dict(test='isolation only: 1 left sleeve proxy translates along +Y, SI, ramp up 23 frames, hold 21, return over 20, then 69 frames decay. No keyframes. Negative clearance measures proxy contact, with a 4mm cushion.',samples=a),indent=1),'utf8')

