import bpy,re,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((base.parent/'V56/Blender').glob('*.blend'))),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s
s.frame_set(354)
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
obj={re.sub(r'\.\d{3}$','',o.name[5:]):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / ')}
def geo(k):
 o=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=o.data;v=np.empty((len(m.vertices),3),'f');t=np.empty((len(m.loop_triangles),3),'i')
 m.vertices.foreach_get('co',v.ravel());m.loop_triangles.foreach_get('vertices',t.ravel())
 return v.astype(float),t
def tree(v,t):return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
def f(v):return np.round(v*1000,2)
groups=['0935','0936','0972','0941','0942','0938','0939']

for k in groups:
 o=obj[k];v,t=geo(k)
 print(k,len(o.data.vertices),len(v),len(t),f(v.min(0)),f(v.max(0)),[m.name for m in o.modifiers],[n.name for n in o.data.materials])
 if k in ['0935','0936']:print([(g.name,len([0 for i in o.data.vertices if any(x.group==g.index for x in i.groups)]))for g in o.vertex_groups][:24])
for n in arm.pose.bones:
 if n.name.startswith(('DEF-Wrist','DEF-Forearm')):print(n.name,f(np.array(n.head)),f(np.array(n.tail)))
out={}
for frame in (354,870,905,1045,1219,1220,1238,1270,1333,1373,1470,1550,1690,1782):
 s.frame_set(frame)
 q={k:geo(k)for k in groups}
 t={k:tree(*vals)for k,vals in q.items()}
 for k in groups:
  out[k+'t']=q[k][1];out[k+'_'+str(frame)]=q[k][0]
 for k,armK,rim in [('0935','0938','0941'),('0936','0939','0942')]:
  v,i=q[k];hs=t[k].overlap(t['0972'])
  if not hs:continue
  p,r=np.array(hs).T
  ids=np.unique(i[p]);bod=np.unique(q['0972'][1][r])
  near=[t['0972'].find_nearest(u)for u in v]
  dist=np.array([np.dot(np.asarray(n),(u-x)) for u,(x,n,_,_) in zip(v,near)])
  print(frame,k,'hits',len(hs),len(ids),len(bod),'centroid',f(v[ids].mean(0)),'neg',sum(dist<0),f(dist.min()),'cuff/outer hits',[(a,len(t[k].overlap(t[a])))for a in [armK,rim]])
  if frame==354:
   print('id',ids[:55]);print(f(v[ids[:8]]))
np.savez(base/'Temp/cuffprobe.npz',**out)
