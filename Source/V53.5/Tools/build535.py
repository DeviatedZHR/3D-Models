import sys,os
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from base535 import *
import kit535 as k
from mathutils import Quaternion
from math import pi
def mat(name,rgb):
 m=B.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 node=m.node_tree.nodes.get('Principled BSDF')
 node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=.73
 return m
def fill(c,name,p,t):
 m=B.meshes.new(name);m.from_pydata((p*.001).tolist(),[],t.tolist());m.update()
 assert len(m.polygons)==len(t);m.polygons.foreach_set('use_smooth',np.ones(len(t),bool))
 o=B.objects.new(name,m);c.objects.link(o);return o
def bind(o,rig,names,ii,wt):
 for j in np.unique(ii):
  v0,h=np.where((ii==j)&(wt>1.e-7))
  if len(v0):
   vg=o.vertex_groups.new(name=str(names[j]))
   for u,w in zip(v0,wt[v0,h]):vg.add([int(u)],float(w),'REPLACE')
 mod=o.modifiers.new('基石少女 · S1 骨架','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=False
def group(o,name,ids):
 g=o.vertex_groups.new(name=name);g.add(np.asarray(ids,int).tolist(),1.,'REPLACE')
 return g
def attach(sc):
 objs=ids(sc);arm=rigof(sc)
 DD=np.load(U5/'offset.npy')
 changes={}
 for n,o in objs.items():
  if n in ['0972','0973']:continue
  dv=DD[k.lab==n]
  if n in ('0959','0960','0965','0966') and (U5/'rem.npy').exists():dv=dv+np.load(U5/'rem.npy')[k.lab==n]
  if abs(dv).max()<1e-6:continue
  assert len(dv)==len(o.data.vertices)
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  key=o.shape_key_add(name='V53.5 · 原体适衣',from_mix=False)
  delta=(dv@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T)*.001
  dst=np.empty((len(dv),3),'f');key.data.foreach_get('co',dst.ravel())
  key.data.foreach_set('co',np.ascontiguousarray(dst+delta,dtype='f').ravel());key.value=1
  changes[n]=np.round(np.percentile(k.lens(dv),[50,95,100]),3).tolist()
 print('garments',len(changes),flush=True)
 r=np.load(U5/'rig.npz');p=r['p_bind']+np.load(U5/'body.npy')-k.q
 short=np.load(U5/'shorts.npz');shw=np.load(U5/'shortbind.npz')
 sk=objs['0972'];pars=sk.data.materials[0]
 print('skin nodes',[(x.type,x.name)for x in pars.node_tree.nodes][:12])
 print('skin colors',[list(x.inputs['Base Color'].default_value)for x in pars.node_tree.nodes if x.type=='BSDF_PRINCIPLED'])
 for n in ['0972','0973']:
  old=objs[n];old.name='S1 archived '+n
  c=old.users_collection[0]
  o=fill(c,'V53.5 / '+n,p if n=='0972' else short['p'],r['f']if n=='0972'else short['f'])
  o['id524']=n;w=r if n=='0972'else shw
  bind(o,arm,r['names'],w['idx'],w['ws'])
  if n=='0972':
   m=o.data;m.materials.append(pars)
   src=k.d['src']
   for domain,key,arr in [('POINT','X1_vertex',src),('FACE','X1_region',k.d['tag'])]:
    a=m.attributes.new(key,'INT',domain);a.data.foreach_set('value',arr.astype('i'))
   group(o,'V53.5 · 大腿减压',np.flatnonzero(k.lens(np.load(U5/'body.npy')-k.q)>.000001))
   group(o,'V53.5 · 颈部接头',np.flatnonzero(k.lens(r['p']-k.q)>.000001))
   group(o,'V53.4 · 原始皮肤',np.where(src>=0)[0])
   uv=m.uv_layers.new(name='X1 原面 UV');tt=np.zeros((len(m.loops),2),'f');tt[:len(k.d['uv'])]=k.d['uv'];uv.data.foreach_set('uv',tt.ravel())
  else:
   o.data.materials.append(mat('V53.5 · 雾蓝针织',(.53,.575,.703)))
   att=o.data.attributes.new('PMX_Cloth1','INT','FACE')
   att.data.foreach_set('value',short['source_triangle'].astype('i'))
  for col in list(old.users_collection):col.objects.unlink(old)
  objs[n]=o
 for n in ('0938','0939'):
  for mod in objs[n].modifiers:
   if mod.type=='NODES'and mod.name.startswith('529'):
    for nd in mod.node_group.nodes:
     for x in nd.inputs:
      if x.type=='OBJECT' and x.default_value and tag(x.default_value)=='0972':x.default_value=objs['0972']
 from contact535 import add_contacts
 add_contacts(objs)
 activate(sc,0)
 rr.dump(A5/'adaptation.json',changes)
 return objs
def coords(o,dg):
 g=o.evaluated_get(dg);m=g.data
 w=np.array(g.matrix_world)
 return morph10.coords(m.vertices)@w[:3,:3].T+1000*w[:3,3]
def trial(sc,objs):
 from hit535 import audit
 for f in [0,171,37,130,140,160]:
  activate(sc,f);dg=C.evaluated_depsgraph_get();a={n:coords(o,dg)for n,o in objs.items()}
  v=np.vstack([a[n]if n not in ['0972','0973']else k.v[k.lab==n]for n in k.ids])
  if not f:
   delta=k.lens(v-k.v-np.load(U5/'offset.npy'))
   print('error',[(n,round(float(max(delta[k.lab==n])),2))for n in k.ids if max(delta[k.lab==n])>.02])
   print('skin and short position',np.max(abs(k.body()-a['0972'])),np.max(abs(np.load(U5/'shorts.npz')['p']-a['0973'])))
  print('FRAME',f)
  audit(a['0972'],k.T,v,a['0973'],np.load(U5/'shorts.npz')['f'],log=False)
  np.savez(U5/('proto%d.npz'%f),p=a['0972'],u=a['0973'],v=v)
def start():
 s1=loadS();C.preferences.filepaths.save_version=0
 for sc in list(B.scenes):
  if sc!=s1:B.scenes.remove(sc)
 C.window.scene=s1;bpy.ops.scene.new(type='FULL_COPY');sc=C.scene
 sc.name='01  V53.5  ·  基石少女';sc['trial']='T1'
 s1.name='02  S1  ·  原样对照'
 rigof(sc).name='V53.5 / Keystone'
 for n,o in ids(sc).items():o.name='V53.5 / '+n
 lut={o:ids(sc)[n] for n,o in ids(s1).items()}
 lut[rigof(s1)]=rigof(sc)
 for y in sc.objects:
  for m in y.modifiers:
   if m.type!='NODES' or not m.node_group:continue
   group=m.node_group=m.node_group.copy()
   if group.animation_data:
    for dr in group.animation_data.drivers:
     for w in dr.driver.variables:
      for t in w.targets:
       if t.id in lut:t.id=lut[t.id]
   for nd in group.nodes:
    for v0 in nd.inputs:
     if v0.type=='OBJECT'and v0.default_value in lut and tag(v0.default_value) not in ['0972','0973']:
      v0.default_value=lut[v0.default_value]
 activate(sc,0);obs=attach(sc)
 assert len(ids(sc))==len(k.ids) and len(ids(s1))==len(k.ids)
 return sc,s1,obs
if __name__=='__main__':
 sc,s1,obs=start();trial(sc,obs)
