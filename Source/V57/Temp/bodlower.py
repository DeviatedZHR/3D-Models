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


v=rest[b]
ids=[8312,8333,8351,8382,8464,8514]
def mm(y):return np.round(np.asarray(y)*1e3,1).astype(float).round(2).tolist()
for i in ids:
 j=np.linalg.norm(v-v[i]*[-1,1,1],axis=1).argmin()
 print(i,mm(v[i]),j,mm(v[j]))
def mask(x,lo,hi):
 q=np.clip((x-lo)/(hi-lo),0,1);return q*q*(3-2*q)
zone=mask(v[:,1],.027,.064)*mask(v[:,2],1.008,.94)*mask(v[:,2],.81,.89)*mask(np.abs(v[:,0]),.055,.11)*mask(np.abs(v[:,0]),.202,.15)
for n in map(int,args):
 s.frame_set(n)
 x,w,p=map(pts,[a,b,c]);tr=bvh(w,tri[b]);tt=bvh(p,tri[c]);to=bvh(x,tri[a]);before=tr.overlap(tt)
 print('F',n,len(before),'skin gap',mm([tt.find_nearest(tuple(w[i]))[-1]for i in ids]),'coat',mm([to.find_nearest(tuple(w[i]))[-1]for i in ids]))
 if not before:continue
 for delta in range(1,20):
  t=w.copy();t[:,1]+=zone*delta*.00025
  tx=bvh(t,tri[b]);h=tx.overlap(tt)
  if not h:break
 print('offset',delta*.25,len(h),'new over',len(tx.overlap(to)))
