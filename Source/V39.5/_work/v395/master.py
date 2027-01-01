"""Install contact responses in editable, continuous vertex groups. Keep V36's rigid transport, PMX rest, UV and rig unmodified."""
from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
s=load(v/(args[0]+'.blend'));at(1)
mod('lap/patch')['apply'](s)
def install(fp):
 a=np.load(v/(fp+'.npz'));T=a['T'].astype(int).tolist()
 write=mod('trim/sim')['write']
 S={}
 for i,name in enumerate(a['names']):
  o=s.objects[name];M=a['m%d'%i];U=a['u%d'%i]
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  sk=o.data.shape_keys
  base=np.empty((len(o.data.vertices),3),'f');sk.key_blocks[0].data.foreach_get('co',base.ravel())
  wp=[('',np.ones(len(base)))]
  if 'w%d'%i in a:
   wp=[];groups=a['w%d'%i]
   for l,weights in enumerate(groups.T):
    if weights.max()<1e-6:continue
    g=o.vertex_groups.new(name='39.5 · '+['袖根','肘区','袖身','袖口'][l]+' · 响应权重')
    for j,x in enumerate(weights):
     if x>1.e-6:g.add([j],float(x),'REPLACE')
    wp.append((g.name,weights))
  S[o.name]=[]
  for g,wgt in wp:
   n=0
   for h,(d,q) in enumerate(zip(M,U.T)):
    if np.abs(d*wgt[:,None]).max()<.000006:continue
    k=o.shape_key_add(name='39.5 · '+(g.split(' · ')[1] if g else '随动' if i in (3,7) else '衣压')+' · %02d'%(h+1),from_mix=False);k.slider_min=-1.1;k.slider_max=1.1
    k.data.foreach_set('co',np.ascontiguousarray(base+d,'f').ravel())
    if g:k.vertex_group=g
    write(k,T,q);n+=1
   S[o.name].append((g,n))
  sk.update_tag();o.data.update()
 return S
if __name__=='__main__':
 S=install(args[2])
 mod('hand/release')['apply'](s)
 mod('elbow')['apply'](s)
 save('groups',S);at(701)
 s.name='01 · 基石少女 V39.5 D · 动作保真与接触'
 s['39.5 · 方法']='原始动捕重定向，踝支撑，肩袖张力，局部接触代理与二次运动离线缓存。无风。'
 s['39.5 · 复核']='701–1276 / 24fps。动作片段间为衔接段。压缩模式只匹配本动作。'
 for m in list(s.timeline_markers):
  if 701<=m.frame<=1276:s.timeline_markers.remove(m)
 for m,f in [('D / 挥手',719),('D / 鞠躬',813),('D / 落座',900),('D / 坐稳',965),('D / 起身',1029),('D / 行走',1092),('D / 收尾',1247)]:s.timeline_markers.new(m,frame=f)
 t=bpy.data.texts.new('00 · V39.5 使用说明');t.write((v/'intro.txt').read_text('utf8'))
 at(701);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(v/(args[1]+'.blend')),compress=True,relative_remap=False)
