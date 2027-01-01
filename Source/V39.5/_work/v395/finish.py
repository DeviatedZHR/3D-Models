from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
s=load(v/'D2.blend');at(1)
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def window(f,a,b):
 return smooth((f-a)/5)*smooth((b-f)/5)
def guard(s):
 # Guard only the compression contributions over the crotch/hip band.
 # Fade protection in and out around measured contact intervals. Keep the original cloth fold.
 for n in ('挂颈内裙','侧裙','钴蓝','下摆铆钉'):
  o=sel('31 · '+n);x=P(o);sk=o.data.shape_keys
  W=smooth((x[:,2]-810)/91)*smooth((1090-x[:,2])/92)
  if n=='下摆铆钉':W[:]=0
  a=sk.animation_data.action
  chan={c.data_path:c for l in a.layers for st in l.strips for g in st.channelbags for c in g.fcurves}
  base=np.empty_like(x,dtype='f');sk.key_blocks[0].data.foreach_get('co',base.ravel())
  modes=[];vals=[]
  for k in sk.key_blocks:
   ext=k.name.startswith('39.5 · 侧片')
   if not (k.name.startswith('39.5 · 衣压') or ext):continue
   fc=chan[k.path_from_id('value')];pts=fc.keyframe_points;arr=np.empty((len(pts),2),'f');pts.foreach_get('co',arr.ravel());f=arr[:,0]
   if ext:
    arr[:,1]*=smooth((f-1086)/6);pts.foreach_set('co',arr.ravel());fc.update()
   if not W.any():continue
   co=np.empty_like(base);k.data.foreach_get('co',co.ravel())
   modes.append((base-co)*W[:,None])
   vals.append(arr[1:-1,1])
  if not modes:continue
  t=np.arange(701,1277)
  active=window(t,710,733)+window(t,767,801)+window(t,894,915)+window(t,1075,1276)
  A=np.array(vals).T*active[:,None];D=np.array(modes).reshape(len(modes),-1)
  H=A@D;E,Q=np.linalg.eigh(H@H.T);I=np.argsort(-E);I=I[E[I]>1.e-10][:70];U=Q[:,I]
  M=U.T@H;rho=np.abs(U).max(0);M*=rho[:,None];U/=rho
  write=mod('trim/sim')['write']
  for l,vec in enumerate(M):
   k=o.shape_key_add(name='39.5 · 胯上缘限压 %02d'%l,from_mix=False);k.slider_min=-1.1;k.slider_max=1.1
   k.data.foreach_set('co',np.ascontiguousarray(base+vec.reshape(-1,3),'f').ravel());write(k,t.tolist(),U[:,l])
  sk.update_tag();o.data.update()
 # Undo the rejected lateral shift near the seat. Keep the measured walk correction only.
 tmp=np.load(v/'unlock.npy');tmp[1085-701:]=0
 np.save(v/'rollback.npy',-tmp)
 code=(v/'hand/adapt.py').read_text('utf8').replace("p/'controls.npy'","p.parent/'rollback.npy'")
 U={'__file__':str(v/'hand/adapt.py')};exec(code,U);U['apply'](s)
guard(s)
if 'nohand' not in args:mod('hand/flat')['apply'](s)
at(701);bpy.context.preferences.filepaths.save_version=0
s['39.5 · 腰侧']='髋缘压力保护与动态侧片。袖、裙、领巾缓存匹配 701–1276。'
bpy.ops.wm.save_as_mainfile(filepath=str(v/'approved.blend'),compress=True,relative_remap=False)
