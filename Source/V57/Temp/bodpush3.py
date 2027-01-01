import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import combinations
root=Path('D:/model')
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'V56.1/Blender/基石少女-V56.1-R1.blend'),load_ui=False,use_scripts=False)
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

def attrs(k):
 m=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 att=m.attributes['P1_garment']
 pos=np.empty((len(att.data),3),'f');att.data.foreach_get('vector',pos.ravel());return pos
la=attrs(a)
print('evaluated attr',[(int(i),np.round(rest[a][i]*1e3).astype(int).tolist(),np.round(la[i]*1e3).astype(int).tolist())for i in [133,136,137,139,707,709,710,711,726,728,729,730,731,732,733,734,735,737,741,1582,1584,1585,1586,1589,1595,1598]])
frames=list(map(int,args))
def mask(x,lo,hi):
 q=np.clip((x-lo)/(hi-lo),0,1);return q*q*(3-2*q)
skirt=mask(np.abs(la[:,0]),.135,.175)*mask(np.abs(la[:,1]),.08,.036)*mask(la[:,2],1.00,.93)
chest=np.zeros(len(la));chest[[133,136,137,139,313,317,318,320,321,2240]]=1.
for n in frames:
 s.frame_set(n)
 x,w,p=map(pts,[a,b,c]);tr=bvh(w,tri[b]);tt=bvh(p,tri[c]);before=bvh(x,tri[a]).overlap(tr)
 if not before:continue
 ids=np.unique(tri[a][np.array(before)[:,0]])
 other=np.unique(tri[a][np.array(bvh(x,tri[a]).overlap(tt),int).reshape(-1,2)[:,0]])
 print(n,len(before),'ids',ids.tolist(),'body',other.tolist(),'coverage',float((skirt+chest)[ids].min()))
 for i in range(1,16):
  y=x.copy();y[:,0]+=(skirt+chest)*.001*i*np.sign(la[:,0])
  mt=bvh(y,tri[a])
  hits=mt.overlap(tr);body=mt.overlap(tt)
  if not hits and not body:break
 print(n,'mm',i,'residual',len(hits),'body',len(body),'arms',len(mt.overlap(bvh(pts('0938'),tri['0938']))),len(mt.overlap(bvh(pts('0939'),tri['0939']))))
