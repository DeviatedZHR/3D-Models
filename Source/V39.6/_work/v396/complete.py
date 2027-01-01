"""Transfer derived contact loads to the re-opened XPBD candidate. Leaves visible scene and rig intact."""
from pathlib import Path
exec(Path(__file__).with_name('common.py').read_text('utf8'))
s=load(v/'candidate.blend');at(1)
d=np.load(v/'refine.npz');T=d['T'].astype(int).tolist()
write=mod('apply')['write'];tag='39.6 · 层间约束'
for i,n in enumerate(d['names']):
 if f'coef{i}'not in d:continue
 o=s.objects[str(n)];sk=o.data.shape_keys
 R=np.empty((len(o.data.vertices),3),'f');sk.key_blocks[0].data.foreach_get('co',R.ravel())
 for l,(m,q)in enumerate(zip(d[f'mode{i}'],d[f'coef{i}'].T)):
  k=o.shape_key_add(name=f'{tag} · {l:02d}',from_mix=False);k.slider_min=-1.15;k.slider_max=1.15
  amp=(.81 if i in (6,7,8,14)else 1.)
  k.data.foreach_set('co',np.ascontiguousarray(R+m*amp,'f').ravel());write(k,T,q)
 o.data.update();sk.update_tag()
g=np.load(v/'relief.npy')
for n in d['names'][9:12]:
 o=s.objects[str(n)];sk=o.data.shape_keys
 for l in sk.animation_data.action.layers:
  for st in l.strips:
   for cb in st.channelbags:
    for fc in cb.fcurves:
     if '39.6 · XPBD'not in fc.data_path:continue
     kp=fc.keyframe_points
     h=np.empty((len(kp),2),'f');kp.foreach_get('co',h.ravel());assert len(h)==len(g)+2
     h[1:-1,1]*=1.-g
     kp.foreach_set('co',h.ravel());fc.update()
 sk.update_tag();o.data.update()
print(mod('palm/seat')['apply'](s,701,1276,cache=v/'palm/soft.npz'))
print('saved markers',flush=True)
bpy.data.texts['00 · V39.6 复核说明'].write('\n终审层在低模模拟之后处理掌心承托、内衬压缩、领巾卸载和屈髋时前裙片的支撑限位。复算请参照归档。\n')
s['V39.6 · 主片']='D 动作亲和性及接触复测。运动参考为私有项目中的 B、D。本片为关键帧烘焙。'
s.frame_start=701;s.frame_end=1276;at(750);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'final.blend'),compress=True,relative_remap=False)
bpy.ops.file.report_missing_files()
