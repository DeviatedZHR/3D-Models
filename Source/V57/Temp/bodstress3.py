import bpy,sys,json,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import combinations
root=Path('D:/model')
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(root/'V57/Temp/基石少女-V57-T501.blend'),load_ui=False,use_scripts=False)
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


def world(k):
 o=obj[k].evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.data
 w=np.asarray(o.matrix_world)
 x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
 return x@w[:3,:3].T+w[:3,3]


from hashlib import sha256
mods=[]
for m in ['bodice','sweep']:
 exec((root/('V57/Tools/'+m+'.py')).read_text('utf8'))
 if not obj[b if m=='sweep' else a].modifiers.get('S1 · 内裙后幅与后背净空' if m=='sweep' else 'S1 · 里外衣片净空'):
  mods.append(globals()['install_'+m](s))
doc=dict(mods=mods,rows=[],source=sha256((root/'V57/Tools/sweep.py').read_bytes()).hexdigest())
frames=list(map(int,args))
for n in frames:
 s.frame_set(n)
 pts0={k:world(k)for k in [a,b,c]}
 row={'f':n}
 for name,offset in [('actual',0),('translated',np.array([12.73,-10.26,0.]))]:
  trees={k:bvh(pts0[k]+offset,tri[k])for k in [b,c]}
  row[name]=len(trees[b].overlap(trees[c]))
  if name=='actual':row['coat']=len(trees[b].overlap(bvh(pts0[a],tri[a])))
 h=trees[b].overlap(trees[c])
 if h:
  ids=np.unique(tri[b][np.array(h)[:,0]])
  u=bvh(pts0[c],tri[c]);v=pts0[b]
  vals=sorted((u.find_nearest(tuple(v[j]))[3],int(j),np.array(u.find_nearest(tuple(v[j]))[1]).round(2).tolist())for j in ids)
  print([(round(1e3*d,4),j,[round(k,2)for k in m])for d,j,m in vals[:3]])
  print(n,'range',np.round(rest[b][ids].min(axis=0)*1e3).astype(int).tolist(),np.round(rest[b][ids].max(axis=0)*1e3).astype(int).tolist())
 doc['rows'].append(row)
 if (len(doc['rows'])%16==0):print(n,row,flush=True)
(root/'V57/Audit/bodStress.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
