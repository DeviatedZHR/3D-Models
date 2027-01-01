"""Build the editable, default-off V51 body keys on the two original V49 roles. No garment keys."""
import sys,bpy,hashlib,json,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent
S=np.load(D/'Audit/shapes.npz')
manifest=json.loads((D/'Audit/source.json').read_bytes())
def digest(file):
 with file.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def coords(c):
 a=np.zeros((len(c),3),'f');c.foreach_get('co',a.ravel());return a
rec={}
keys={'A':'V51 A · 轻盈','B':'V51 B · 均衡','C':'V51 C · 充实'}
for role in ['master','game']:
 dest=D/'Blender'/(role+'.blend')
 src=R/manifest[role]['path'];assert digest(src)==manifest[role]['sha256']
 def body():
  return bpy.context.scene.objects['47 · 连续基础身体' if role=='master' else 'Game_0972']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.frame_set(1)
 ob=body();assert np.array_equal(S['O'],coords(ob.data.vertices)) and ob.data.shape_keys is None
 base=ob.shape_key_add(name='Basis',from_mix=False)
 for k,n in keys.items():
  key=ob.shape_key_add(name=n,from_mix=False)
  key.relative_key=base;key.slider_min=0.;key.slider_max=1.
  key.data.foreach_set('co',S[k].ravel());key.value=0
 ob.active_shape_key_index=0
 ob['V51 说明']='仅体型候选。A、B、C 单独置 1，其他置 0。旧衣物与旧动作不适配。选择前维持 0。'
 s['V51 status']='静态体型研究。参见 V51-四组灰模.blend。不使用旧动作修正表。'
 bpy.context.view_layer.update()
 if dest.exists():
  prev=D/'Temp'/'Trial01'/'Blender'/dest.name
  assert prev.is_file() and digest(prev)==digest(dest)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
 ob=body();s=bpy.context.scene
 stored=ob.data.shape_keys.key_blocks;assert all(sk.value==0 for sk in list(stored)[1:])
 assert np.array_equal(coords(stored[0].data),S['O'])
 rows={}
 # The master has a visibility driver for each of its two armature modifiers.
 # Mute the drivers in this unsaved test session only.
 if ob.animation_data:
  for fc in ob.animation_data.drivers:
   if fc.data_path.endswith('show_viewport'):fc.mute=True
 bpy.context.view_layer.update()
 modstate=[m.show_viewport for m in ob.modifiers]
 for m in ob.modifiers:m.show_viewport=False
 for k,n in keys.items():
  sk=stored[n];assert np.array_equal(coords(sk.data),S[k])
  sk.value=1;bpy.context.view_layer.update()
  geo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  err=float(np.max(np.linalg.norm(coords(geo.vertices)-S[k],axis=1))*1000)
  assert err<.001,(role,n,err)
  rows[k]=dict(error_mm=err,shape=n,mesh_sha256=hashlib.sha256(S[k].tobytes()).hexdigest())
  sk.value=0
 for m,v in zip(ob.modifiers,modstate):m.show_viewport=v
 rec[role]={'source':manifest[role],'model_sha256':digest(dest),'neutral_body':ob.name,'rest_evaluation_without_modifiers':rows}
 print('REOPEN',role,len(ob.data.vertices),rows,flush=True)
(D/'Audit'/'reopen.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding='utf8')
