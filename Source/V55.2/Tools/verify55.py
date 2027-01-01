"""Read-only Blender audit. Run --factory-startup --disable-autoexec -P verify55.py -- INPUT.blend OUTPUT.json.
The map, image dependency classification and seam definitions are those of the installed 541 B1 audit.
"""
import bpy, hashlib, sys, os, collections, json, time
import numpy as np
from pathlib import Path
H=hashlib.sha256
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)==2 and args[0].lower().endswith('.blend'):
 src,dst=map(lambda x:Path(x).resolve(),args)
else:
 tag=args[0] if args else 'R1'
 assert tag.replace('-','').replace('_','').isalnum()
 mode=args[2] if len(args)>2 else 'read'
 assert mode in ('read','temp')
 src=(base/'Blender'/('基石少女-V55.2-'+tag+'.blend') if mode=='read' else base/'Temp'/(tag+'.blend'))
 dst=base/'Audit'/('verify-'+tag+'.json')
assert dst.parent==(base/'Audit').resolve()
dst.parent.mkdir(exist_ok=True)

assert src.suffix.lower()=='.blend' and dst.suffix.lower()=='.json'
mp=Path(__file__).resolve().parents[2]/'3D角色网页/基石少女-V54.1-互动测试/neck/map.json'
pairs=json.loads(mp.read_bytes())
up,lo,ear=[np.asarray(pairs[k]).T for k in ('up','low','ear')]
sha=H(src.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
B,C=bpy.data,bpy.context
start=time.time()
out=dict(file_sha256=sha,blender=bpy.app.version_string,map_sha256=H(mp.read_bytes()).hexdigest())
assert not bpy.context.preferences.filepaths.use_scripts_auto_execute
def by(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode('utf8')
def coords(seq,name='co',width=3,dtype='f'):
 a=np.empty((len(seq),width),dtype=dtype)
 if a.size:seq.foreach_get(name,a.ravel())
 return a
def pose(o):
 x=coords(o.data.vertices); M=np.asarray(o.matrix_world,dtype='d')
 world=x@M[:3,:3].T+M[:3,3]
 assert np.isfinite(world).all()
 return world
def topo(m):
 h=H(by([len(m.vertices),len(m.edges),len(m.polygons),len(m.loops)]))
 for items,key,k in [(m.edges,'vertices',2),(m.polygons,'loop_start',1),(m.loops,'vertex_index',1)]:
  h.update(coords(items,key,k,'i').tobytes())
 return h.hexdigest()
def seam(x):
 n,f,b=[x[k] for k in ('0009','0010','0972')]
 return [float(np.linalg.norm(p-q,axis=1).max()*1000.) for p,q in [(n[up[0]],f[up[1]]),(n[lo[0]],b[lo[1]]),(f[ear[0]],f[ear[1]])]]
def deps():
 ids=list(B.all_ids)
 norm=lambda p:os.path.normcase(os.path.normpath(bpy.path.abspath(str(p))))
 weak=collections.Counter(norm(i.library_weak_reference.filepath) for i in ids if i.library_weak_reference and i.library_weak_reference.filepath)
 raw=collections.Counter(norm(p) for p in bpy.utils.blend_paths(absolute=False,packed=False,local=False) if p)
 d=dict(libraries=[s.name for s in B.libraries],missing=sorted(i.name_full for i in ids if i.is_missing),linked=sorted(i.name_full for i in ids if i.library),external=dict(raw-weak),missing_groups=[],external_scripts=[])
 for t in list(B.node_groups)+[i.node_tree for i in ids if getattr(i,'node_tree',None)]:
  for n in t.nodes:
   if n.type=='SCRIPT' and n.mode=='EXTERNAL':d['external_scripts'].append(t.name)
   if n.type=='GROUP' and not n.node_tree:d['missing_groups'].append(t.name)
 images={}
 for i in B.images:
  if i.source in ('GENERATED','VIEWER'):continue
  size=list(i.size);n=len(i.pixels)
  images[i.name]={'size':size,'colorspace':i.colorspace_settings.name,'packed':[H(k.packed_file.data).hexdigest() for k in i.packed_files],'decoded':bool(min(size)>0 and n and all(np.isfinite(i.pixels[j]) for j in (0,n//2,n-1)))}
 out.update(dependencies=d,images=images)
def actions():
 h=H(); count=total=0
 for a in sorted(B.actions,key=lambda o:o.name):
  h.update(by(a.name))
  for l in a.layers:
   for s in l.strips:
    for c in s.channelbags:
     for f in c.fcurves:
      count+=1;total+=len(f.keyframe_points)
      h.update(by([c.slot_handle,f.data_path,f.array_index,f.extrapolation]))
      for attr in ('co','handle_left','handle_right'):h.update(coords(f.keyframe_points,attr,2).tobytes())
      h.update(coords(f.keyframe_points,'interpolation',1,'i').tobytes())
 out['actions']=dict(count=len(B.actions),curves=count,keys=total,sha256=h.hexdigest())
def inspect(tag,frames):
 s=next(q for q in B.scenes if q.get('trial')==tag);C.window.scene=s
 objs=sorted([o for o in s.objects if o.type=='MESH' and not o.hide_render],key=lambda o:o.name)
 sk=sorted([o for o in s.objects if o.type=='ARMATURE'],key=lambda o:o.name)
 h=H()
 for o in sk:
  for b in o.data.bones:
   h.update(by((o.name,b.name,b.parent.name if b.parent else '',b.use_deform)))
   h.update(np.array(b.matrix_local,'f').tobytes())
 d=out[tag]=dict(visible=len(objs),frame_count=len(frames),armatures={a.name:len(a.data.bones) for a in sk},bones_sha256=h.hexdigest(),frames={},key_geometry={},source_topology={o.name:topo(o.data) for o in objs})
 special={o.get('id524'):o for o in objs if o.get('id524') in ('0009','0010','0972','0422','0423','0012','0538','0539')}
 for k,o in special.items():
  if tag=='B1' and k=='0538':
   last=o.data.shape_keys.key_blocks[-1]
   assert last.name=='V552 · 侧后聚束' and last.value==1 and not last.mute
  if o.data.shape_keys:d['key_geometry'][k]={v.name:H(coords(v.data).tobytes()).hexdigest() for v in o.data.shape_keys.key_blocks}
 paths={o.name:H() for o in objs}
 errors=[]
 for j in frames:
  s.frame_set(j);C.view_layer.update();dg=C.evaluated_depsgraph_get();points={};pos,top,rig,original_top,f1_top=H(),H(),H(),H(),H();total=0
  for o in objs:
   ob=o.evaluated_get(dg);x=pose(ob);total+=len(x)
   buf=x.astype('f').tobytes();paths[o.name].update(buf)
   pos.update(by([o.name,len(x)]));pos.update(buf)
   top.update(by(o.name));top.update(bytes.fromhex(topo(ob.data)))
   if o.name!='K2 / R1.Sweeps':
    f1_top.update(by(o.name));f1_top.update(bytes.fromhex(topo(ob.data)))
   if o.name not in ('K2 / F1.SideLocks','K2 / R1.Sweeps'):
    original_top.update(by(o.name));original_top.update(bytes.fromhex(topo(ob.data)))
   if o.get('id524') in ('0009','0010','0972'):points[o.get('id524')]=x
  for o in sk:
   ob=o.evaluated_get(dg);rig.update(np.asarray(ob.matrix_world,'f').tobytes())
   rig.update(np.asarray([tuple(b.matrix) for b in ob.pose.bones],dtype='f').tobytes())
  d['frames'][str(j)]=dict(vertices=total,world_f32=pos.hexdigest(),topology=top.hexdigest(),pose=rig.hexdigest())
  if tag=='B1':
   d['frames'][str(j)]['original_topology']=original_top.hexdigest()
   d['frames'][str(j)]['f1_topology']=f1_top.hexdigest()
   errors.append(seam(points))
  if j%32==0:print(tag,j,total,round(time.time()-start,1),flush=True)
 d['mesh_world_f32']={k:v.hexdigest() for k,v in paths.items()}
 if tag=='B1':
  n=special['0009'];attr=n.data.attributes['KS541_JawIndex'];face=special['0010']
  assert len(n.data.vertices)==220 and sorted((i,v.value-1) for i,v in enumerate(attr.data) if v.value)==sorted(map(tuple,pairs['up']))
  keys=list(face.data.shape_keys.key_blocks)[1:];assert len(keys)==20
  d['seams']=dict(neck_vertices=len(n.data.vertices),columns=['jaw_ear70','neck_body22','ear_root26'],jaw_mapping_verified=True,neutral_max_mm=np.max(errors,axis=0).tolist(),tested_frames=[0,37,85,130,160,171],single_key_max_mm={})
  tests=[]
  for j in d['seams']['tested_frames']:
   s.frame_set(j);C.view_layer.update()
   assert all(abs(k.value)<1.e-7 for k in keys)
   for k in keys:
    k.value=1.;C.view_layer.update();dg=C.evaluated_depsgraph_get()
    assert abs(k.value-1.)<1.e-6 and not k.mute
    m=seam({q:pose(special[q].evaluated_get(dg)) for q in ('0009','0010','0972')})
    tests.append(m);k.value=0.
    table=d['seams']['single_key_max_mm'];table[k.name]=np.maximum(m,table.get(k.name,[0,0,0])).tolist()
   C.view_layer.update()
  d['seams']['single_key_cases']=len(tests);d['seams']['max_mm']=np.max(errors+tests,axis=0).tolist()
deps();actions();print('actions',out['actions'],'images',len(out['images']),flush=True)
inspect('A1',[0,37,85,130,160,171]);inspect('B1',range(172))
assert sha==H(src.read_bytes()).hexdigest()
out['checks_ok']=bool(not any(out['dependencies'].values()) and all(q['packed'] and q['decoded'] for q in out['images'].values()) and out['B1']['visible']==131 and 'K2 / F1.SideLocks' in out['B1']['source_topology'] and max(out['B1']['seams']['max_mm'])<.001)
dst.write_text(json.dumps(out,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
print('DONE',out['checks_ok'],out['B1']['seams']['max_mm'],round(time.time()-start,1),flush=True)
# Separate reference assertions keep verify-F1.json and verify-R1.json directly comparable.
baseline=json.loads((root/'V55.1/Audit/verify-F1.json').read_bytes())
assert baseline['file_sha256']=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
assert out['checks_ok'] and baseline['checks_ok']
for k in ('A1','actions','map_sha256','dependencies','images'):
 assert out[k]==baseline[k],k
u,v=baseline['B1'],out['B1']
assert set(v['source_topology'])-set(u['source_topology'])=={'K2 / R1.Sweeps'}
assert all(v['source_topology'][k]==q for k,q in u['source_topology'].items())
for k in ('armatures','bones_sha256','frame_count','seams'):
 assert u[k]==v[k],k
assert u['frames'].keys()==v['frames'].keys()
for fr,d in u['frames'].items():
 assert d['vertices']+2624==v['frames'][fr]['vertices'] and d['topology']==v['frames'][fr]['f1_topology']
 for k in ('pose','original_topology'):
  assert d[k]==v['frames'][fr][k],(fr,k)
diff=[n for n,val in u['mesh_world_f32'].items() if v['mesh_world_f32'][n]!=val]
assert diff==['K2 / 0538.001'],diff
for n,k in u['key_geometry'].items():
 new=v['key_geometry'][n]
 assert all(new[x]==q for x,q in k.items()),n
 assert set(new)-set(k)==({'V552 · 侧后聚束'} if n=='0538' else set()),n
print('R1 vs F1 geometry, pose, original keys, seams and dependency checks passed.',flush=True)
