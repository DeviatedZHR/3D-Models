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
for k in [a,b]:
 print(k,len(obj[k].data.vertices),len(rest[k]),[m.name for m in obj[k].modifiers],info(rest[k]),info(restattr(k)))
pins=np.where(np.array([bvh(rest[e],tri[e]).find_nearest(tuple(v))[3]for v in rest[a]])<1.e-6)[0]
print('pins',len(pins),pins.tolist())
if args[0]=='test':
 exec((root/'V57/Tools/bodice.py').read_text('utf8')); print(install_bodice(s))
frames=list(map(int,args[1:]))
for n in frames:
 s.frame_set(n)
 xyz={k:pts(k)for k in obj};trees={k:bvh(x,tri[k])for k,x in xyz.items()}
 hits=trees[a].overlap(trees[b])
 print('FRAME',n,{f'{k}/{j}':len(trees[k].overlap(trees[j]))for k,j in [(a,b),(a,c),(b,c),('0938',a),('0939',a)]},flush=True)
 if not hits:continue
 for k,l,i in [(a,b,0),(b,a,1)]:
  ids=np.unique(tri[k][np.array(hits)[:,i]])
  print(k,ids.tolist() if len(ids)<70 else len(ids),'pins',np.intersect1d(ids,pins).tolist() if k==a else '')
  print('rest',info(rest[k][ids]),'actual',info(xyz[k][ids]),'attr',info(restattr(k)[ids]))
  q=[]
  for idx in ids:
   v=xyz[k][idx];p,u,j,d=trees[l].find_nearest(tuple(v));q.append([round(float((v-p)@u*1000),3),int(idx),bbox(v),np.array(u).round(3).tolist(),round(trees[c].find_nearest(tuple(v))[3]*1000,3)])
  q.sort()
  print(q[:3],q[-2:])
