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
 keys.update_tag();o.data.update();s.frame_set(701)
 return {'mode_count':int(coeff.shape[1])}
