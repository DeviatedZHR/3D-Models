import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx536 import *
from build535 import *
def start():
 bpy.ops.wm.open_mainfile(filepath=str(P5),load_ui=False);C.preferences.filepaths.save_version=0
 t=next(s for s in B.scenes if s.get('trial')=='T1')
 for s in list(B.scenes):
  if s!=t:B.scenes.remove(s)
 activate(t,0);bpy.ops.scene.new(type='FULL_COPY');sc=C.scene;sc.name='01  V53.6 · U1  体型与适衣';sc['trial']='U1';t.name='02  V53.5 · T1  对照'
 oo=ids(sc);rigof(sc).name='V53.6 / Keystone'
 for n,o in oo.items():o.name='V53.6 / '+n
 lut={o:oo[n] for n,o in ids(t).items()};lut[rigof(t)]=rigof(sc)
 for y in sc.objects:
  for m in y.modifiers:
   if m.type!='NODES' or not m.node_group:continue
   group=m.node_group=m.node_group.copy()
   if group.animation_data:
    for dr in group.animation_data.drivers:
     for w in dr.driver.variables:
      for a in w.targets:
       if a.id in lut:a.id=lut[a.id]
   for nd in group.nodes:
    for u in nd.inputs:
     if u.type=='OBJECT'and u.default_value in lut:u.default_value=lut[u.default_value]
 activate(sc,0)
 return sc,t,oo
def modify(sc,oo,extra=True):
 skin=oo['0972'];p=np.load(U6/'pbind536.npy');skin.data.vertices.foreach_set('co',np.asarray(p*.001,'f').ravel());skin.data.update()
 for name,h0,h1 in [('小腿',140,565),('大腿',565,835),('髋部',835,1121),('胸廓',1121,1350)]:
  q=k.body();g=np.flatnonzero((q[:,2]>=h0)&(q[:,2]<h1)&(k.lens(q-np.load(U6/'body536.npy'))>1e-6));group(skin,'V53.6 · '+name,g)
 D=np.load(U6/'wear.npy')
 for n,o in oo.items():
  delta=D[k.lab==n]
  if np.max(abs(delta))<.000001:continue
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  key=o.shape_key_add(name='V53.6 · 重配裁片',from_mix=False)
  dst=np.empty((len(delta),3),'f');key.data.foreach_get('co',dst.ravel())
  key.data.foreach_set('co',np.ascontiguousarray(dst+.001*delta@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T,dtype='f').ravel());key.value=1
 if (U6/'short4.npz').exists():
  sh=np.load(U6/'short4.npz');o=oo['0973'];o.data.vertices.foreach_set('co',np.asarray(sh['p']*.001,'f').ravel())
  o.vertex_groups.clear()
  for m in list(o.modifiers):
   if m.type=='ARMATURE':o.modifiers.remove(m)
  bind(o,rigof(sc),np.load(k.U/'rig.npz')['names'],sh['idx'],sh['ws'])
  o.data.update()
 if (R6/'Tools/coat536.py').exists():
  import coat536
  coat536.apply(oo)
  import finish940
  finish940.apply(oo)
 if extra and (R6/'Tools/sleeve536.py').exists():
  import sleeve536b as sleeve536
  sleeve536.apply(oo)
  import seam536,badge536
  seam536.apply(oo)
  badge536.apply(oo)
  import badgefix536
  badgefix536.apply(oo)
  import finish937
  finish937.apply(oo)
 activate(sc,0)
def geom(o,dg):
 m=o.evaluated_get(dg).data;v=coords(o,dg);m.calc_loop_triangles()
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return v,f
def track(o):
 m=o.data
 c=m.attributes.get('map536') or m.attributes.new('map536','INT','CORNER')
 ix=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ix)
 c.data.foreach_set('value',ix);m.update()
def indexed(o,dg):
 v,f=geom(o,dg);m=o.evaluated_get(dg).data
 if len(v)==len(o.data.vertices):return v,f,np.arange(len(v))
 ix=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ix)
 src=np.empty(len(m.loops),'i');m.attributes['map536'].data.foreach_get('value',src)
 mapto=np.full(len(o.data.vertices),-1,'i');mapto[src]=ix
 assert (mapto>=0).all(),(o.name,sum(mapto<0))
 rev=np.zeros(len(v),'i');rev[ix]=src
 return v[mapto],rev[f],mapto
