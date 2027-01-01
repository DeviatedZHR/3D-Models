"""Evaluate L1's embedded expression alongside the native body clip, with auto-execution off."""
from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
exec((base/'Tools/helper.py').read_text('utf8'))
import numpy as np
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
txt=bpy.data.texts['L1 · 试播表情.py']
assert txt.as_string().strip()==(base/'Tools/toggle.py').read_text('utf8').strip()
assert not txt.use_module
src=hashlib.sha256(path.read_bytes()).hexdigest()
authored=json.loads((base/'Audit'/('expression-'+tag+'.json')).read_bytes())
pairs=json.loads((root/'3D角色网页/基石少女-V54.1-互动测试/neck/map.json').read_bytes())
up,lo,ear=[np.asarray(pairs[k]).T for k in ('up','low','ear')]
def positions(o):
 m=evaluate(o);p=np.empty((len(m.data.vertices),3),np.float32);m.data.vertices.foreach_get('co',p.ravel())
 mat=np.asarray(m.matrix_world)
 return p@mat[:3,:3].T+mat[:3,3]
def signature(o):
 return hashlib.sha256(positions(o).tobytes()).hexdigest()
proof=json.loads((root/'V55.1/Audit/verify-F1.json').read_bytes())
assert s.render.use_compositing and s.compositing_node_group and 'SilverEdge' in s.view_layers[0].aovs.keys()
assert not any('R1.Sweeps' in o.name for o in s.objects)
assert 'R1.Bob' in obj('0538').data.attributes
assert not any(k.name.startswith('V552') for k in obj('0538').data.shape_keys.key_blocks)
assert obj('F1.SideLocks') and obj('0538')
tables=[cheek]+list({tree(id,j) for id in ('0422','0423') for j in (2,6)})
assert all(len(t.animation_data.drivers) for t in tables)
# The text won't override a manual facial edit.
q=obj('0010').data.shape_keys.key_blocks
q['Smile'].value=.24
try:
 exec(txt.as_string(),{})
 raise AssertionError('Unexpected overwrite')
except RuntimeError as exc:
 assert '占用' in str(exc) and abs(q['Smile'].value-.24)<1.e-5
q['Smile'].value=0.
seq=(0,9,19,36,46,49,51,53,57,62,66,74,82,89,96,101,109,123,124)
baseline={}
for fr in seq:
 s.frame_set(fr);baseline[fr]=[signature(obj(k)) for k in ('0538','F1.SideLocks')]
exec(txt.as_string(),{})
record=[]
for fr in range(125):
 s.frame_set(fr);update()
 for k,values in authored[fr].items():
  block=obj(k).data.shape_keys.key_blocks
  assert all(block[n].value==v for n,v in values.items())
 for t in tables:
  assert all(d.is_valid for d in t.animation_data.drivers)
  val=label(t,'553 · 合眼量').outputs[0].default_value
  assert abs(val-q['Blink'].value)<1.e-5,(fr,t.name,val,q['Blink'].value)
 if fr in baseline:assert baseline[fr]==[signature(obj(k)) for k in ('0538','F1.SideLocks')]
 n,f,b=[positions(obj(k)) for k in ('0009','0010','0972')]
 delta=[float(np.linalg.norm(p-r,axis=1).max()*1000.) for p,r in [(n[up[0]],f[up[1]]),(n[lo[0]],b[lo[1]]),(f[ear[0]],f[ear[1]])]]
 assert max(delta)<.001
 record.append(delta)
 if fr%32==0:print('checked',fr,flush=True)
s.frame_set(57);assert q['Blink'].value==1.
exec(txt.as_string(),{})
assert all(obj(k).data.shape_keys.animation_data.action is None for k in authored[0])
for k,vals in authored[0].items():assert all(obj(k).data.shape_keys.key_blocks[n].value==0. for n in vals)
assert src==hashlib.sha256(path.read_bytes()).hexdigest()
out=dict(source=src,shape_slots=len(authored[0]),n_frames=len(record),driver_trees=[t.name for t in tables],no_hair_change_frames=seq,body='0-124',seam_max_mm=np.max(record,axis=0).tolist(),toggled_off_at_57=True,manual_edit_guard=True)
(base/'Audit'/('check-expression-'+tag+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('PASS',out,flush=True)
