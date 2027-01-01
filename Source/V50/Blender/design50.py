"""Build editable V50 split assets from V49 edits without interpolated or baked previews."""
import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/k) for k in ('Blender','Fabric','Tools')]
from sew50 import *
import fabric50,bmesh,inspect_edit
mapping=read(root/'Rig/cloth50.json')
seam=read(root/'Rig/seams50.json')
bones=[b['name'] for b in read(root/'Rig/rig156.json')]
geos={974:root/'Tailor/facing.npz',975:root/'Lining/lining.npz'}
def lmap(k):return np.array(mapping['mapping'][str(k)])
def cloth(s,role,k):
 data=np.load(geos[k])
 name='Game_%04d'%k if role=='game' else extras[k]
 me=bpy.data.meshes.new(extras[k])
 faces=data['quad'].tolist()+data['tri'].tolist() if 'quad'in data else data['faces'].tolist()
 me.from_pydata(data['pos'].tolist(),[],faces)
 me.update()
 assert not me.validate()
 o=bpy.data.objects.new(name,me)
 part(s,role,938 if k==974 else 946).users_collection[0].objects.link(o)
 for face in me.polygons:face.use_smooth=True
 if k==974:
  ma=part(s,role,943).data.materials[0]
  chart=np.c_[data['pos'][:,1],data['pos'][:,0]]
  chart=(chart-chart.min(0))/np.ptp(chart,axis=0)
 else:
  ma=bpy.data.materials.new('50 · 月白贴身内搭');ma.use_nodes=True
  col=[((v/255+.055)/1.055)**2.4 for v in [197,199,209]]+[1.]
  ma.diffuse_color=col;ma.use_backface_culling=True
  n=next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  n.inputs['Base Color'].default_value=col;n.inputs['Roughness'].default_value=.64
  chart=data['chart'].copy();chart[:,0]/=64;chart[:,1]=(chart[:,1]-940)/390
 me.materials.append(ma)
 uv=me.uv_layers.new(name='Tailor50')
 for f in me.polygons:
  ii=np.asarray(f.vertices);t=chart[ii].copy()
  if k==975 and np.ptp(t[:,0])>.6:t[t[:,0]<.5,0]+=1.
  for j,a in zip(f.loop_indices,t):uv.data[j].uv=a
 for i,(js,ws)in enumerate(zip(data['ids'],data['weights'])):
  for j,w in zip(js,ws):
   if w>0:(o.vertex_groups.get(bones[j]) or o.vertex_groups.new(name=bones[j])).add([i],float(w),'REPLACE')
 mount(o,s,role)
 A=data['anchors']
 for t,(start,end) in mapping['ranges'].items():
  m=(A>=start)&(A<end)
  if not m.any():continue
  arr=np.full(len(A),-1,'i');arr[m]=lmap(t)[A[m]-start]
  append_stitch(o,part(s,role,int(t)),arr)
 o['Construction']='Shared edge anchors after skin and garment contact' if k==974 else 'Independent torso shell / arm openings / high waist'
 o['AnchorCount']=int(np.sum(A>=0))
def align_weights(ob,strip,cols):
 for idx,target in enumerate(cols):
  if target<0:continue
  for g in list(ob.data.vertices[idx].groups):
   vg=ob.vertex_groups[g.group]
   if vg.name in bones or vg.name.startswith(('DEF-','V36-','Sleeve_')):vg.remove([idx])
  for g in strip.data.vertices[target].groups:
   name=strip.vertex_groups[g.group].name
   if name not in bones:continue
   (ob.vertex_groups.get(name)or ob.vertex_groups.new(name=name)).add([idx],g.weight,'REPLACE')
def trim(ob):
 cfg=read(root/'Rig/selvage50.json');cut={tuple(sorted(t)) for t in cfg['triangles']}
 u=ob.data;before=len(u.vertices)
 bm=bmesh.new();bm.from_mesh(u)
 drop=[f for f in bm.faces if tuple(sorted(v.index for v in f.verts))in cut]
 print('SELVAGE',ob.name,len(drop),len(cut),len(bm.faces),flush=True)
 assert len(drop)==len(cut)
 bmesh.ops.delete(bm,geom=drop,context='FACES_ONLY')
 for e in list(bm.edges):
  if not e.link_faces:bm.edges.remove(e)
 bm.verts.ensure_lookup_table()
 uv=bm.loops.layers.uv.active
 for t in cfg.get('added',[]):
  vs=[bm.verts[i] for i in t]
  coords=[next(iter(a.link_loops))[uv].uv.copy() for a in vs]
  f=bm.faces.new(vs);f.smooth=True
  for loop,co in zip(f.loops,coords):loop[uv].uv=co
 bm.to_mesh(u);bm.free();u.update()
 assert len(u.vertices)==before and len(u.polygons)==cfg['kept']
def slack(o,k):
 if not (root/'Lining/ease.npz').exists():return
 a=np.load(root/'Lining/ease.npz')
 ix=np.unique(lmap(k),return_index=True)[1]
 order=np.argsort(lmap(k)[ix]);ix=ix[order]
 assert np.array_equal(lmap(k)[ix],np.arange(len(o.data.vertices)))
 d=a['d'+str(k)][ix]
 m=o.data
 def get(c):
  x=np.empty(d.size,'f');c.foreach_get('co',x);return x.reshape(-1,3)
 base=get(m.vertices)
 if m.shape_keys:
  for b in m.shape_keys.key_blocks:
   x=get(b.data);factor=a['f947'][ix,None] if k==947 and b.name.startswith('Fit_') else 1.
   b.data.foreach_set('co',np.asarray(base+d+(x-base)*factor,'f').ravel())
 m.vertices.foreach_set('co',np.asarray(base+d,'f').ravel());m.update()
def run(role,src):
 info=read(src/(role+'-bindings.json'))
 assert digest(src/(role+'.blend'))==info['model_sha256']
 s=load(src/(role+'.blend'));s.frame_set(1)
 fabric50.apply()
 strip=part(s,role,943)
 if role=='game':write(rig/'strip50-groups.json',[i.name for i in strip.vertex_groups])
 for k in [937,938,939,940,946,947]:
  o=part(s,role,k)
  obs=[o]
  if role=='master':
   ref=bpy.data.objects['47 · 运行索引 · Game_%04d'%k]
   obs.append(ref)
  if k==947:
   for ob in obs:trim(ob)
  if k in [940,946,947]:
   for ob in obs:slack(ob,k)
  if k in [946,947]:continue
  cols=np.full(len(o.data.vertices),-1,'i')
  for q in seam['rows']:
   if q['piece']==k:cols[lmap(k)[q['local']]]=lmap(943)[q['strip'][0]]
  for ob in obs:align_weights(ob,strip,cols)
  append_stitch(o,strip,cols)
  gain=np.load(root/'Rig/ease50.npz')[str(k)]
  o.data.attributes.new('release50','FLOAT','POINT').data.foreach_set('value',gain[np.unique(lmap(k),return_index=True)[1]])
 fit_strip(s,role)
 for k in (974,975):cloth(s,role,k)
 s['V49Mode']='EDIT / V50 / independent motion and contacts'
 s['GeneralMotion']='V50 可编辑静态底版。时间线由 keystone.py replay 装配。'
 t=bpy.data.texts.new('00 · V50 服装与回放');t.write('V50 · '+roles[role]+'\n0943 为缝线驱动。974 双肩贴边，975 独立内搭。按材料保留拆点，变形后用几何节点缝合。\n动作在 Motion，离线修正在 Cache。此静态文件保留全部网格与贴图，未加载动作。\n')
 s.frame_set(1);bpy.context.view_layer.update()
 path=models/(role+'.blend')
 staging=temp/('save-'+role+'.blend')
 if staging.exists():raise FileExistsError(staging)
 save(staging);os.replace(staging,path);s=load(path)
 assert pose_signature(s)==read(rig/(role+'-skeleton.json')) and not node_tables()
 info['model_sha256']=digest(path);info['meshes']=meshes(s,role)
 write(motion/(role+'-bindings.json'),info)
 out=inspect_edit.inspect(path,role)
 write(rig/(role+'-edit-baseline.json'),out)
 diff=inspect_edit.compare(read(src/(role+'-edit-baseline.json')),out)
 write(valid.parent/'V50'/(role+'-changes.json'),diff)
 assert not diff['skeleton_changed'] and not diff['missing_action_owners']
 print('SAVED',role,info['model_sha256'],diff['changed_objects'],flush=True)
for role in ['game','master']:run(role,root/'Temp/input')
