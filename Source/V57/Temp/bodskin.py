import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import combinations
root=Path('D:/model')
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'V57/Temp/基石少女-V57-T1.blend'),load_ui=False,use_scripts=False)
s=next(q for q in bpy.data.scenes if q.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354)
obj={k:next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') and not o.hide_render)for k in ('0940','0943','0972','0938','0939')}
obj['Dress']=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
carrier=bpy.data.objects['N1 · 步行位移']
def pts(k):
 o=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.data
 w=np.array(carrier.matrix_world.inverted()@o.matrix_world)
 x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
 return x@w[:3,:3].T+w[:3,3]
def tris(k):
 m=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get()).data;t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel());return t
def bvh(x,t):return BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)
def bbox(x):return (x*1000).round(2).tolist()
def info(x):return [bbox(x.min(axis=0)),bbox(x.mean(axis=0)),bbox(x.max(axis=0))]
tri={k:tris(k)for k in obj};rest={k:pts(k)for k in obj}
a,b,c,e='0940','Dress','0972','0943'
def restattr(k):
 att=obj[k].data.attributes['P1_garment']
 pos=np.empty((len(att.data),3),'f');att.data.foreach_get('vector',pos.ravel());return pos

for n in map(int,args):
 s.frame_set(n)
 x,w,p=map(pts,[a,b,c]);tr=bvh(w,tri[b]);tt=bvh(p,tri[c]);before=tr.overlap(tt)
 def mm(y):return np.round(y*1e3,1).astype(float).round(1).tolist()
 print('F',n,len(before),'knee',mm(p[[8751,8631]].mean(0)-p[[6080,6288]].mean(0)),mm(p[[2314,2194]].mean(0)-p[[6080,6288]].mean(0)))
 if not before:continue
 ids=np.unique(tri[b][np.array(before)[:,0]])
 print('ids',ids.tolist(),'rest',mm(rest[b][ids].min(0)),mm(rest[b][ids].max(0)),'now',mm(w[ids].mean(0)))
 q=[]
 for i in ids:
  l,u,j,d=tt.find_nearest(tuple(w[i]))
  q.append([round(float((w[i]-l)@u*1000),3),int(i),mm(w[i]),mm((w[i]-l)),np.round(np.array(u),2).astype(float).round(2).tolist()])
 print(sorted(q)[:3])
