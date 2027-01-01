"""V51.2 editable study. Build only from unassembled V50.1 master and game."""
import bpy,sys,numpy as np,json,hashlib,os
from pathlib import Path
sys.dont_write_bytecode=True
E=Path(__file__).resolve().parent;R=E.parents[1];V=E.parent
def sha(path):
 with open(path,'rb') as file:return hashlib.file_digest(file,'sha256').hexdigest()
def read(path):return json.loads(path.read_bytes())
def write(path,val):path.write_text(json.dumps(val,ensure_ascii=False,indent=1),'utf8')
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 bpy.context.preferences.filepaths.save_version=0
 sc=bpy.context.scene;sc.frame_set(1)
 bpy.context.view_layer.update()
 return sc
def co(m):
 a=np.empty((len(m),3),'f');m.foreach_get('co',a.ravel());return a
def evaluated(objs):
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 v={}
 for k,o in objs.items():
  eo=o.evaluated_get(dg);m=np.asarray(eo.matrix_world)
  v[k]=co(eo.data.vertices)@m[:3,:3].T + m[:3,3]
 return v
def toggle(sc,i):
 sc[PROP]=i;sc.update_tag();sc.frame_set(1);bpy.context.view_layer.update()
def update(o,key,p):
 key.data.foreach_set('co',np.asarray(p,dtype=np.float32).ravel())
 o.data.shape_keys.update_tag();o.data.update();o.update_tag()
def err(x):return float(np.max(np.linalg.norm(x,axis=1))*1000)
def report(stage,rows):
 print(stage,'max/mm',sorted(rows.items(),key=lambda a:-a[1])[:4],flush=True)
def sig():
 ar={o.name:[(b.name,b.parent.name if b.parent else '',[list(row) for row in b.matrix_local])for b in o.data.bones]for o in bpy.data.objects if o.type=='ARMATURE'}
 return hashlib.sha256(json.dumps(ar,sort_keys=True).encode()).hexdigest()
def snapshot(o):
 key=o.data.shape_keys
 names=[] if not key else [v.name for v in key.key_blocks if not v.name.startswith('V51.2 ') and v.name!='V51.2Basis']
 mesh=o.data
 h=hashlib.sha256(co(mesh.vertices).tobytes())
 for v in mesh.vertices:
  h.update(repr([(g.group,g.weight)for g in v.groups]).encode())
 for k in ['loops','polygons']:
  seq=getattr(mesh,k);arr=np.empty(len(seq),'i')
  seq.foreach_get('vertex_index' if k=='loops' else 'loop_start',arr)
  h.update(arr.tobytes())
 for name in names:h.update(name.encode());h.update(co(key.key_blocks[name].data).tobytes())
 for uv in mesh.uv_layers:
  a=np.empty(len(mesh.loops)*2,'f');uv.data.foreach_get('uv',a);h.update(a.tobytes())
 h.update(str([(m.name,m.type)for m in o.modifiers]).encode())
 h.update(str([m.name for m in o.material_slots]).encode())
 return h.hexdigest()
PROP='V512_Model'
KEY=['','V51.2 D1','V51.2 E1','V51.2 E2','V51.2 E3']
paths=[R/'V51/Temp/fit-O.npz']+[V/'Temp'/f'fit-{i}.npz' for i in ['D1','E1','E2','E3']]
fingerprint={p.name:sha(p) for p in paths}
targets=[dict(np.load(p))for p in paths]
assert sha(paths[1])==read(R/'V51.1/Mapping/handoff.json')['files']['工程记录/Temp/fit-1.npz']
spec=read(V/'Audit/design.json')
for label in ['D1','E1','E2','E3']:
 assert fingerprint[f'fit-{label}.npz']==spec[label]['sha256']
assert len(targets[0])==128
assert np.array_equal(targets[1]['Game_0972'],targets[2]['Game_0972'])
assert not np.array_equal(targets[1]['Game_0972'],targets[3]['Game_0972'])
assert not np.array_equal(targets[3]['Game_0972'],targets[4]['Game_0972'])
for a in targets[1:]:
 assert all(a[k].shape==v.shape and np.isfinite(a[k]).all() for k,v in targets[0].items())
 assert sorted(a)==sorted(targets[0])
changed=sorted(k for k in targets[0] if any(not np.array_equal(a[k],targets[0][k])for a in targets[1:]))
print(len(changed),'targets',fingerprint,flush=True)
def build(role,trial):
 src=R/'V50.1/Blender'/(role+'.blend')
 dest=E/(role+'.blend')
 log=dict(role=role,source_sha256=sha(src),targets=fingerprint,source=str(src.relative_to(R)),controller=PROP,candidates=['V50.1','D1','E1','E2','E3'],open_at=1,alignment={},omitted={},objects={},predicted={},reopened={})
 assert log['source_sha256']==read(R/'V50.1/Blender'/(role+'-build.json'))['sha256']
 sc=load(src);skeleton=log['skeleton']=sig()
 assert PROP not in sc
 names=read(R/'V49/Rig/Blender/names.json')
 rows=read(E/(role+'-matches.json'))
 objs={};extra={}
 for k in changed:
  rows0=rows.get(k)
  if role=='game':name=k
  elif k in names:name=names[k]
  elif rows0 and rows0[0]['e']<.005:name=rows0[0]['name']
  elif k=='Game_0972':name='47 · 连续基础身体'
  elif k=='Game_0973':name='47 · 安全裤与翻边'
  else:
   log['omitted'][k]='native high-resolution mesh, curve or unequal point order'
   continue
  o=sc.objects[name]
  assert o.type=='MESH' and o.data.users==1 and len(o.data.vertices)==len(targets[0][k]),k
  assert rows0 and name==rows0[0]['name'] and rows0[0]['e']<45,k
  objs[k]=o
  if role=='master':
   hidden=[ob for ob in bpy.data.objects if ob.type=='MESH' and ob.name.endswith('运行索引 · '+k)]
   if hidden:
    assert len(hidden)==1
    obj=hidden[0]
    if len(obj.data.vertices)==len(targets[0][k]) and obj.data.users==1 and err(co(obj.data.vertices)-targets[0][k])<15:
     extra[k]=obj;log['alignment'][k]=obj.name
 assert len(set(o.name for o in objs.values()))==len(objs)
 zero=evaluated(objs)
 assert all(err(zero[k]-targets[0][k])<60 for k in objs)
 print(role,len(objs),'direct',len(extra),'align',len(log['omitted']),'omitted',flush=True)
 allobjs={**objs,**{k+'#':o for k,o in extra.items()}}
 hashes={k:snapshot(o) for k,o in allobjs.items()}
 sc[PROP]=0;sc.id_properties_ui(PROP).update(min=0,max=4,soft_min=0,soft_max=4,default=1,description='仅静态。0 原底版，1 D1 原型收腰，2 E1 舒展收腰，3 E2 自然舒展，4 E3 长腰对照。')
 sc['V51.2']='V512_Model 取 0 关闭，1 D1 原型收腰，2 E1 舒展收腰，3 E2 自然舒展，4 E3 长腰对照。仅静态试衣，原有动作需在确认后重新标定。'
 note=bpy.data.texts.new('00 · V51.2 切换说明')
 note.write('在场景属性的自定义属性中设置 V512_Model。0 是 V50.1 原工程，1、2、3、4 分别切换 D1、E1、E2、E3。仅静置第 1 帧比对，旧解算不可沿用。E1 仅调整服装，E2 和 E3 的髋位分别下调 10 与 20 mm，保持原骨架。'+('母版保留原生高模羽饰、指环和胸针附件，未跟随调整，完整静态外形请用 game.blend 或四组试衣文件查看。' if role=='master' else ''))
 base={}
 for k,o in allobjs.items():
  if not o.data.shape_keys:o.shape_key_add(name='V51.2Basis',from_mix=False)
  blocks=o.data.shape_keys.key_blocks;basis=blocks[0]
  assert o.data.shape_keys.use_relative
  base[k]=co(basis.data).astype(float)
  if k in objs:log['objects'][k]=dict(name=o.name,count=len(base[k]),default_max_mm=err(zero[k]-targets[0][k]))
  for i in range(1,len(KEY)):
   sk=o.shape_key_add(name=KEY[i],from_mix=False);assert sk.name==KEY[i]
   sk.relative_key=basis;sk.slider_min=0.;sk.slider_max=1.;sk.value=0.
   f=sk.driver_add('value');driver=f.driver;driver.type='SCRIPTED'
   v=driver.variables.new();v.name='candidate';v.type='SINGLE_PROP'
   tar=v.targets[0];tar.id_type='SCENE';tar.id=sc;tar.data_path='["'+PROP+'"]'
   driver.expression='1.0 if candidate == '+str(i)+' else 0.0'
   n=k.rstrip('#')
   update(o,sk,base[k]+targets[i][n].astype(float)-targets[0][n])
 print(role,'added keys',flush=True)
 # Measure per-vertex linear response in unmodified neutral rig; undo authored armature
 # offsets without changing the basis. Post-skin stitched points follow their source panel.
 if role=='master':
  response={k:np.zeros((len(base[k]),3,3))for k in objs}
  for axis in range(3):
   i=axis+1
   for k,o in objs.items():update(o,o.data.shape_keys.key_blocks[KEY[i]],base[k]+.08*np.eye(3)[axis])
   toggle(sc,i)
   cur=evaluated(objs)
   for k in objs:response[k][:,:,axis]=(cur[k]-zero[k])/.08
  mats={}
  for k,m in response.items():
   bad=np.abs(np.linalg.det(m))<.1
   m[bad]=np.eye(3);mats[k]=np.linalg.inv(m)
   log['objects'][k]['singular_responses']=int(bad.sum())
 else:mats={}
 for i in range(1,len(KEY)):
  for k,o in objs.items():
   delta=targets[i][k].astype(float)-zero[k]
   update(o,o.data.shape_keys.key_blocks[KEY[i]],base[k]+(np.einsum('nij,nj->ni',mats[k],delta)if k in mats else delta))
  toggle(sc,i)
  for k,o in allobjs.items():
   assert abs(o.data.shape_keys.key_blocks[KEY[i]].value-1)<1e-6,(k,i,o.data.shape_keys.key_blocks[KEY[i]].value)
  cur=evaluated(objs)
  for it in range(2):
   errors={k:err(cur[k]-targets[i][k]) for k in objs}
   report((role,i,it),errors)
   if max(errors.values())<.002 or it==1:break
   for k,o in objs.items():
    if errors[k]<.002:continue
    delta=targets[i][k]-cur[k]
    sk=o.data.shape_keys.key_blocks[KEY[i]]
    update(o,sk,co(sk.data)+(np.einsum('nij,nj->ni',mats[k],delta)if k in mats else delta))
   cur=evaluated(objs)
  log['predicted'][str(i)]=errors
 toggle(sc,0)
 assert max(err(x-zero[k])for k,x in evaluated(objs).items())<.002
 write(E/(role+'-trial.json'),log)
 if trial:return
 assert log['source_sha256']==sha(src) and sig()==skeleton
 assert {p.name:sha(p) for p in paths}==fingerprint
 if dest.exists():
  assert (E/(role+'-verify.json')).is_file()
  assert sha(dest)==read(E/(role+'-verify.json'))['output_sha256']
 toggle(sc,1)
 assert all(max(e.values())<.001 for e in log['predicted'].values())
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 sc=load(dest);assert sc[PROP]==1 and sig()==skeleton
 log['output_sha256']=sha(dest)
 objs={k:sc.objects[val['name']]for k,val in log['objects'].items()}
 extra={k:bpy.data.objects[name]for k,name in log['alignment'].items()}
 allobjs={**objs,**{k+'#':o for k,o in extra.items()}}
 for k,o in allobjs.items():
  assert snapshot(o)==hashes[k],k
  assert all(o.data.shape_keys.key_blocks[name].value==int(name==KEY[1]) for name in KEY[1:])
 for i in [1,2,3,4,0,1,0]:
  toggle(sc,i)
  for k,o in allobjs.items():
   assert all(o.data.shape_keys.key_blocks[KEY[j]].value==int(i==j) for j in range(1,len(KEY))),k
  cur=evaluated(objs);errors={k:err(cur[k]-(targets[i][k]if i else zero[k])) for k in objs}
  report(('reopened',role,i),errors)
  log['reopened'][str(i)]=errors
  assert max(errors.values())<.001
  assert all(np.isfinite(q).all()for q in cur.values())
 assert all(max(e.values())<.001 for e in log['reopened'].values())
 log['rig_basis_old_shapes_weights_uv_topology_modifiers_unchanged']=True
 log['static_only']=True
 write(E/(role+'-verify.json'),log)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:]
 for role in args:
  if role in ('master','game'):build(role,'trial'in args)
