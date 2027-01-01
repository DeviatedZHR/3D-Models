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
from hashlib import sha256
exec((root/'V57/Tools/bodice.py').read_text('utf8'))
meta=install_bodice(s);mod=obj[a].modifiers[-1]
pairs=tri[a]
ii=np.concatenate([pairs[:,[i,(i+1)%3]] for i in range(3)])
def qa(x):
 y=x[pairs]
 q=np.cross(y[:,1]-y[:,0],y[:,2]-y[:,0]);length=np.maximum(np.linalg.norm(q,axis=1),1e-13)
 return q/length[:,None],length*.5*1.e6,np.maximum(np.linalg.norm(x[ii[:,0]]-x[ii[:,1]],axis=1)*1.e3,1.e-9)
def disp(x,idx):return float(np.max(np.linalg.norm(x[idx],axis=1)))*1.e3
def selfhit(x):
 tr=bvh(x,pairs)
 return {(i,j) for i,j in tr.overlap(tr) if i<j and not (set(pairs[i]) & set(pairs[j]))}
def hits(x,t,w,u):return len(bvh(x,t).overlap(bvh(w,u)))
frames=list(range(124,137))+list(range(371,427))+[354,0,41,65,140,154,263,290,300,501,559,647,755,848,863]+list(range(870,2448,23))
rows=[]
for f in frames:
 s.frame_set(f)
 mod.show_viewport=False
 bpy.context.view_layer.update();x=pts(a)
 mod.show_viewport=True
 bpy.context.view_layer.update();y=pts(a)
 d=y-x
 h=disp(d,slice(None));row=dict(frame=f,peak_mm=h)
 if h>.0005:
  before,n,l=qa(x);after,m,k=qa(y)
  key=(n>.001)
  dot=(before*after).sum(1)
  hh=selfhit(y)-selfhit(x)
  row.update(peak_angle=float(np.degrees(np.arccos(np.clip(dot[key].min(),-1.,1.)))),min_area_ratio=float((m/n)[key].min()),max_length_ratio=float((k/l)[l>.3].max()),max_edge_delta_mm=float(np.max(abs(k-l))),flips=int(np.sum((dot<0)&key)),extra_self=len(hh),extra_pairs=sorted(hh)[:5],
    hits={key:hits(y,tri[a],pts(key),tri[key]) for key in [b,c]},evaluated_hits={key:hits(y,tris(a),pts(key),tris(key))for key in [b,c]})
 rows.append(row)
 if len(rows)%20==0:print('evaluated',f,flush=True)
doc=dict(meta=meta,report=rows,source=sha256((root/'V57/Tools/bodice.py').read_bytes()).hexdigest())
(root/'V57/Audit'/('bodQA'+args[0]+'.json')).write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
