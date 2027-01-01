from pathlib import Path
import bpy,numpy as np,sys,os,json
def write(k,T,val):
 k.value=0;k.keyframe_insert('value',frame=T[0]-1)
 k.keyframe_insert('value',frame=T[-1]+1)
 ad=k.id_data.animation_data
 fc=next(c for l in ad.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves if c.data_path==k.path_from_id('value'))
 p=fc.keyframe_points;p.add(len(T))
 p.foreach_set('co',np.c_[[T[0]-1,*T,T[-1]+1],[0.,*val,0.]].astype('f').ravel())
 for pt in p:pt.interpolation='LINEAR'
 fc.update()
def install(s,output_npz_path):
 a=np.load(output_npz_path);T=a['T'].astype(int).tolist();s.frame_set(1)
 for i,name in enumerate(a['names']):
  if not a[f'coef{i}'].shape[1]:continue
  o=s.objects[str(name)]
  base=np.empty((len(o.data.vertices),3),'f')
  if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
  sk=o.data.shape_keys;sk.key_blocks[0].data.foreach_get('co',base.ravel())
  assert not any(k.name.startswith('40 · 压力')for k in sk.key_blocks)
  for h,(mode,seq) in enumerate(zip(a[f'mode{i}'],a[f'coef{i}'].T)):
   key=o.shape_key_add(name='40 · 压力 · %03d'%(1+h),from_mix=False);key.slider_min=-1.15;key.slider_max=1.15
   key.data.foreach_set('co',np.ascontiguousarray(base+mode,'f').ravel());write(key,T,seq)
  o.data.update();sk.update_tag()
 s.frame_set(T[0]);bpy.context.view_layer.update()

p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[2]/'基石少女-V39.6-分层接触.blend'),load_ui=False,use_scripts=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
install(s,p/'pressure.npz')
s.name='01 · 基石少女 V40 · 制作母版'
bpy.data.texts.new('00 · V40 制作母版').write('以 V39.6 最终 E 为基础。骨架、动作、原始 PMX、面部、发型及材质保留。40 · 压力是面向本动作离线求解的局部接触增量，未改角色动作。F1 参考站姿，701–1276 动捕。02 场景保留原 E 版低模物理代理。实时运行版另见导出工程。')
s['V40']='分区接触压力 · 离线增量 · 不改原始绑定或人物轨迹'
bpy.context.preferences.filepaths.save_version=0
s.frame_set(750)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'master.blend'),compress=True,relative_remap=False)
bpy.ops.file.report_missing_files()
