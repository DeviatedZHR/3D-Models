"""Validate applied waist morph vs untreated A0 dress and A3 skin, memory only."""
from pathlib import Path
import bpy,sys, numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
T=Path(__file__).resolve().parent;sys.path.insert(0,str(T));import fit11
C=bpy.context;B=bpy.data
bpy.ops.wm.open_mainfile(filepath=str(T.parents[1]/'V52.10/Blender/V52.10-基石少女.blend'),load_ui=False,use_scripts=False)
sc={s['trial']:s for s in B.scenes}
def obs(s):return {o.get('id524',o.get('id523','')):o for o in s.objects if o.type=='MESH'}
def active(s,f):
 C.window.scene=s;s.frame_set(f);C.view_layer.update()
def evaluate(o):
 q=o.evaluated_get(C.evaluated_depsgraph_get())
 p=fit11._get(q.data.vertices)
 m=np.asarray(q.matrix_world)
 p=p@m[:3,:3].T+m[:3,3]*1000
 q.data.calc_loop_triangles();t=np.empty((len(q.data.loop_triangles),3),'i')
 q.data.loop_triangles.foreach_get('vertices',t.ravel())
 return p,t,BVHTree.FromPolygons((p*.001).tolist(),t.tolist(),all_triangles=True)
def inspect(a,b):
 p,f,t=a;v,g,r=b
 out=t.overlap(r)
 area=p[(p[:,2]>835)&(p[:,2]<1168)&(np.abs(p[:,0])<170)]
 h=np.array([(*q,r.find_nearest(q*.001)[-1]*1000) for q in area])
 return len(out),np.round(h[h[:,-1].argmin()],2).tolist()
d=obs(sc['A3']);a=obs(sc['A0'])
frames=[0,1,37,130]
base={};old={}
for j in frames:
 active(sc['A0'],j);base[j]=[evaluate(a[key]) for key in ['Dress','0940']]
 active(sc['A3'],j);old[j]=evaluate(d['0972'])
 print('before',j,*[inspect(old[j],g) for g in base[j]],flush=True)
active(sc['A3'],0)
print(fit11.apply(d,2),flush=True)
for j in frames:
 active(sc['A3'],j);skin=evaluate(d['0972'])
 print('after',j,*[inspect(skin,g) for g in base[j]],flush=True)
 delta=skin[0]-old[j][0]
 print('range of motion',np.round(np.max(abs(delta),axis=0),5),'edited',np.sum(np.linalg.norm(delta,axis=1)>.001),flush=True)
 if j==0:
  p,f,tree=skin
  for s in [old[j],skin]:
   r,t=s[:2]
   e=np.cross(r[t[:,1]]-r[t[:,0]],r[t[:,2]]-r[t[:,0]])
   if s is skin:print('inverted triangles',np.sum(np.sum(h*e,axis=1)<0))
   h=e

