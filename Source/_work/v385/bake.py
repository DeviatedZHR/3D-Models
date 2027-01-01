import bpy,numpy as np
def apply(s,env):
 s.frame_set(701)
 o=s.objects['银发 · 11 主体 / 颞侧 / 后颈']
 cache=np.load(env['root']/'haircache.npz')
 keys=o.data.shape_keys
 base=np.empty((len(o.data.vertices),3),'f');keys.key_blocks[0].data.foreach_get('co',base.ravel())
 if keys.animation_data and keys.animation_data.action:
  orig=keys.animation_data.action;orig.use_fake_user=True;keys.animation_data.action=orig.copy()
 def shape(n,d):
  k=o.shape_key_add(name=n,from_mix=False);k.relative_key=keys.key_blocks[0]
  k.data.foreach_set('co',(base+d*.001).astype('f').ravel())
  return k
 def track(k,vals):
  k.slider_min=-1.1;k.slider_max=1.1;k.value=0.;k.keyframe_insert(data_path='value',frame=700,group='39 · 发束解算')
  action=keys.animation_data.action
  c=next(c for l in action.layers for st in l.strips for ch in st.channelbags for c in ch.fcurves if c.data_path==k.path_from_id('value'))
  pts=c.keyframe_points;pts.add(len(vals));pts.foreach_set('co',np.c_[np.arange(700,701+len(vals)),np.r_[0.,vals]].astype('f').ravel())
  pts.foreach_set('interpolation',np.full(len(vals)+1,bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value,dtype='i'))
  c.update()
 k=shape('39 · 耳际弯曲与末梢渐收',cache['dc']);k.value=1.
 coeff=cache['coeff']
 for i,delta in enumerate(cache['modes']):
  k=shape('39 · 发束求解 %03d'%(i+1),delta)
  track(k,coeff[:,i])
 keys.animation_data.action.name='39 · 银发物理 · 模态缓存'
 # Parallel transport the existing shoulder clearance on the inner veil using the same continuous field.
 L=s.objects['银发 · 11 额角内衬']
 Y=L.shape_key_add(name='tmp39',from_mix=True)
 pos=np.empty((len(Y.data),3),'f');Y.data.foreach_get('co',pos.ravel());L.shape_key_remove(Y)
 x,y,z=(pos*1000).T
 def step(a,b,p):
  t=np.clip((p-a)/(b-a),0,1);return t*t*(3.-2.*t)
 ref=np.empty_like(pos);L.data.shape_keys.key_blocks[0].data.foreach_get('co',ref.ravel())
 for h,side in [(1,'L'),(-1,'R')]:
  f=step(27,72,h*x)*step(1525,1409,z)
  main=step(-66,-3,y)
  k=L.shape_key_add(name='39 · 同步颈侧内衬.'+side,from_mix=False)
  Q=np.column_stack((h*f*(main*10+1),f*(main*4-3),f*(9+main*18)))
  k.data.foreach_set('co',(ref+.001*Q).astype('f').ravel())
  dv=k.driver_add('value').driver;dv.type='AVERAGE'
  vr=dv.variables.new();vr.name='lift';vr.type='SINGLE_PROP'
  tg=vr.targets[0];tg.id_type='KEY';tg.id=keys;tg.data_path=keys.key_blocks['36 · 肩上发尾让位.'+side].path_from_id('value')
 L.data.shape_keys.update_tag();L.data.update()
 # Additional two-sided clearance envelope reconstructed from moving collar vertices
 import json
 W=np.asarray(json.loads((env['root']/'clearance.json').read_text('utf-8'))['boost'])
 for part in (o,L):
  for i,side in enumerate(['L','R']):
   sk=part.data.shape_keys
   source=sk.key_blocks[('36 · 肩上发尾让位.' if part==o else '39 · 同步颈侧内衬.')+side]
   layer=part.shape_key_add(name='39 · 翻领接触.'+side,from_mix=False)
   rel=sk.key_blocks[0];layer.relative_key=rel
   vals=np.empty((len(source.data),3),'f')
   source.data.foreach_get('co',vals.ravel());layer.data.foreach_set('co',vals.ravel())
   layer.value=0;layer.keyframe_insert(data_path='value',frame=700,group='39 · 翻领接触')
   action=sk.animation_data.action
   cc=next(c for l in action.layers for st in l.strips for ch in st.channelbags for c in ch.fcurves if c.data_path==layer.path_from_id('value'))
   pts=cc.keyframe_points;pts.add(len(W));pts.foreach_set('co',np.c_[np.arange(700,701+len(W)),np.r_[0.,W[:,i]]].astype('f').ravel())
   pts.foreach_set('interpolation',np.full(len(W)+1,bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value,dtype='i'));cc.update()
  sk.update_tag()
 keys.update_tag();o.data.update();s.frame_set(701)
 return {'mode_count':int(coeff.shape[1])}
