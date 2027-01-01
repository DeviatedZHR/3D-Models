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
  o=s.objects[str(name)]
  base=np.empty((len(o.data.vertices),3),'f')
  if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
  sk=o.data.shape_keys;sk.key_blocks[0].data.foreach_get('co',base.ravel())
  assert not any(k.name.startswith('39.6 · XPBD')for k in sk.key_blocks)
  for h,(mode,seq) in enumerate(zip(a[f'mode{i}'],a[f'coef{i}'].T)):
   key=o.shape_key_add(name='39.6 · XPBD · %03d'%(1+h),from_mix=False);key.slider_min=-1.15;key.slider_max=1.15
   key.data.foreach_set('co',np.ascontiguousarray(base+mode,'f').ravel());write(key,T,seq)
  o.data.update();sk.update_tag()
 s.frame_set(T[0]);bpy.context.view_layer.update()
def proxy(s,path):
 # Independent material-space debugger. Not managed by or substituting for the main scene.
 a=np.load(path);sc=bpy.data.scenes.new('02 · V39.6 XPBD 代理 · 静置拓扑与分区');sc.render.fps=24
 for k in range(12):
  name=str(a['names'][k]);m=bpy.data.meshes.new(name+' · XPBD');m.from_pydata(a[f'proxy{k}']*.001,[],a[f'face{k}'].tolist());m.update()
  o=bpy.data.objects.new('代理 · '+name,m);sc.collection.objects.link(o)
  o['Source']=name;o['solver']='48 Hz · 6 iterations · cache in cloth.npz';o.display_type='WIRE'
  w=a[f'weights{k}']
  for label,wt in [('固定',1.-np.minimum(w*2.,1.)),('过渡',1.-abs(w*2.-1)),('自由',np.maximum(w*2.-1,0.))]:
   g=o.vertex_groups.new(name=label)
   for idx,amount in enumerate(wt):
    if amount>0:g.add([idx],float(amount),'REPLACE')
 sc['说明']='代理的材料空间拓扑预览。动态位置在归档的 cloth.npz，原版服装与绑定保持在 01 主场景。'
if __name__=='__main__':
 p=Path(__file__).resolve().parent;args=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=str(p/(args[0]+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
 install(s,p/(args[1]+'.npz'));proxy(s,p/(args[1]+'.npz'))
 s.name='01 · 基石少女 V39.6 · 分层接触与柔性响应'
 for m in s.timeline_markers:
  if m.name.startswith('D / '):m.name='E / '+m.name[4:]
 s['V39.6']='D 基础上的局部接触与离线柔性修正。01 主角。02 低模分区参考。701–1276，24 fps。'
 bpy.data.texts.new('00 · V39.6 复核说明').write((p/'intro.txt').read_text('utf8'))
 s.frame_start=701;s.frame_end=1276;s.frame_set(750)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(args[2]+'.blend')),compress=True,relative_remap=False)

