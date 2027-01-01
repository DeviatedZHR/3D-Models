"""Bind the common editable surface and install V47 on independent V46 copies."""
from pathlib import Path
import sys, bpy, json, hashlib, numpy as np, time, gzip, gc
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from assemble import root,rig,unpack,cols,names
import pack47 as pack,extra47,tracks
def digest(file):
 with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
skin='47 · 连续基础身体'
under='47 · 安全裤与翻边'
prop='03 · 关节平滑与接触'
def all_tracks():
 rows=[dict(**c,folder='Motion')for c in tracks.clips]+extra47.clips
 starts=tracks.spans()+extra47.spans()
 return [(c,start,root/('Site/assets' if c['folder']=='Motion' else c['folder'])/'lab')for c,start in zip(rows,starts)]
def addbody(s,game):
 arm=s.objects['Keystone'if game else'RIG_FEMEND']
 old=[s.objects[n]for n in (['Game_%04d'%i for i in [559,844,848,849,850,971]]if game else ['肩颈 · 挂领内侧','手掌与前臂.R','手掌与前臂.L','双腿 · 原始轮廓','35 · 安全裤 · 靛蓝贴身内层','46 · 靛蓝贴身内衬'])]
 fabric=old[4].data.materials[0]
 bodymat=old[0].data.materials[0]
 new=[]
 for i,(label,n)in enumerate([(skin,'body'),(under,'shorts')]):
  a=dict(np.load(root/'Anatomy'/(n+'.npz')))
  pp=a['pos'];T=a['faces']
  m=bpy.data.meshes.new(label+' · '+('三角运行'if game else'可编辑原面'))
  # Both editions share IDs. Quad split in the runtime is the fixed 0-2 diagonal.
  m.from_pydata(pp.tolist(),[],T.tolist() if game else a['tri'].tolist()+a['quad'].tolist())
  m.update()
  assert not m.validate()
  o=bpy.data.objects.new(f'Game_{972+i:04d}'if game else label,m)
  group=bpy.data.collections.new(('47.01 · 身体'if not i else'47.02 · 贴身层'))
  s.collection.children.link(group);group.objects.link(o)
  m.materials.append(fabric if i else bodymat)
  m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
  for key in ['region','anchor','old_index']:
   if key in a:m.attributes.new('v47_'+key,'INT','POINT').data.foreach_set('value',a[key].astype('i'))
  for b in np.unique(a['ids']):
   w=np.where(a['ids']==b,a['weights'],0.).sum(1)
   if np.max(w)==0.:continue
   name=rig[int(b)]['name'];assert name in arm.data.bones,name
   g=o.vertex_groups.new(name=name)
   for v in np.flatnonzero(w):g.add([int(v)],float(w[v]),'REPLACE')
  mod=o.modifiers.new('47 · 156 骨','ARMATURE');mod.object=arm
  mod.use_deform_preserve_volume=False
  o['source47']=digest(root/'Anatomy'/(n+'.npz'));o['surface']='拓扑分区见 v47_region。1–3 躯干，4–9 上肢，10–15 下肢。'
  o['role']=label;o['weights']='4 weights max / shared vertex IDs / LBS'
  new.append(o)
 for o in old:
  for coll in list(o.users_collection):
   if coll in list(s.collection.children_recursive) or coll==s.collection:coll.objects.unlink(o)
  if not o.users:bpy.data.objects.remove(o)
 bpy.context.view_layer.update()
 return new
def install(game,probe=False):
 role='游戏运行版'if game else'制作母版';short='game' if game else'master'
 src=next((root.parent/'V46').glob('*'+role+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 s.name=('40 · V47 游戏运行版' if game else '01 · V47 制作母版')
 s.frame_set(1)
 c=s.objects['V46 · 通用形变'];c.name=pack.CONTROL
 c[prop]=1.;c.id_properties_ui(prop).update(min=0,max=1,default=1,description='姿态计算的表面增量，包含旧片段。')
 O=addbody(s,game)
 print('NEW',role,[(o.name,len(o.data.vertices),len(o.data.polygons),len(o.vertex_groups))for o in O],flush=True)
 extra47.extend(s,game)
 print('EXTRA',s.frame_end,flush=True)
 if probe:
  for t in [1,701,2180,2451,s.frame_end]:
   s.frame_set(t);bpy.context.view_layer.update()
   print('frame',t,[np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box).mean(0) for o in O],flush=True)
  return
 finish(s,c,O,src,short,role,game)
def args():
 return sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else ['master','game']

def shadow(s,c,O):
 # Master native rig is kept for authoring. The game palette gives exact playback of
 # frozen tracks despite the original master bendy bones, stretch and IK constraints.
 path=next(root.glob('*V47-游戏运行版.blend'))
 with bpy.data.libraries.load(str(path),link=False)as (src,dst):
  assert 'Keystone'in src.objects;dst.objects=['Keystone']
 rig2=dst.objects[0];rig2.name='47 · 运行姿态参考 156'
 assert rig2.animation_data and rig2.animation_data.action
 s.collection.objects.link(rig2)
 rig2.hide_set(True)
 for o in O:
  native=o.modifiers[0]
  m=o.modifiers.new('47 · 运行版对齐','ARMATURE');m.object=rig2
  for mod,expr in [(native,'strength < 0.5'),(m,'strength >= 0.5')]:
   for key in ('show_viewport','show_render'):
    pack.bind(mod,key,c,pack.GW)
    path=mod.path_from_id(key)
    f=next(t for t in o.animation_data.drivers if t.data_path==path)
    f.driver.type='SCRIPTED';f.driver.expression=expr
def switch(o,c):
 mod=o.modifiers[-1]
 for k in ['show_render','show_viewport']:pack.bind(mod,k,c,prop)
def finished_skin(s,c,O,sample,oldframes):
 info={}
 if not sample:raise RuntimeError('Missing tracks')
 for o,k in zip(O,['body','shorts']):
  labels=[];sets=[]
  for tag,frames in [('legacy',oldframes)]+[(rec['id'],np.arange(a,a+rec['frames']))for rec,a,_ in sample]:
   with np.load(root/'Anatomy/Delta'/(tag+'.npz'))as u:
    sets.append((u[k+'_idx'],u[k]))
    assert len(u[k])==len(frames)
   labels.extend(frames)
  info[k]=pack.direct(o,c,prop,o.name,np.array(labels),sets)
  print('PACK',k,info[k],flush=True)
  del sets;gc.collect()
 return info
def garments(s,c,game,sample,oldframes):
 receipt={}
 def obj(k):return s.objects[k if game else names[k]]
 for k in names:
  o=obj(k)
  for m in list(o.modifiers):
   if m.name.startswith(('46 · 01','46 · 02')):
    g=m.node_group;o.modifiers.remove(m)
    if g.users==0:bpy.data.node_groups.remove(g)
  for att in ('c4601','c4602'):
   if o.data.attributes.get(att):o.data.attributes.remove(o.data.attributes[att])
 for desc,layer in [(pack.GT,'pose'),(pack.GS,'collision')]:
  r=receipt[layer]={}
  blocks={}
  for rec,start,folder in sample:
   path=folder/(rec['id']+'-'+layer+'.gz')
   blocks[rec['id']]=list(unpack(path))
  old=list(unpack(root/'Site/assets/legacy-overlay.gz'))if layer=='collision'else[]
  wanted=set(k for g in blocks.values()for k,_,_,_ in g)|{k for k,*_ in old}
  for k in sorted(wanted):
   o=obj(k);size=len(o.data.vertices)
   # Explicitly scatter WebGL material splits onto Blender polygon vertices.
   idx=cols[k]
   assert idx.min()>=0 and idx.max()<size,(k,len(idx),idx.max(),size)
   rows=[];sets=[]
   for raw,frames in [(old,oldframes)]+[(blocks[rec['id']],np.arange(a,a+rec['frames']))for rec,a,folder in sample]:
    for name,ids,j,dx in raw:
     if k!=name:continue
     uniq,first,rev=np.unique(idx[j],return_index=True,return_inverse=True)
     v=dx[:,first]
     assert np.max(np.abs(v[:,rev.reshape(-1)].astype('i')-dx))<=1,(name,'split mismatch')
     rows.extend(frames[ids]);sets.append((uniq,v.astype('f')*.00001))
   r[k]=pack.direct(o,c,desc,k,np.asarray(rows),sets)
   print('LAYER',layer,k,len(rows),flush=True)
  del blocks;gc.collect()
 return receipt
def finish(s,c,O,src,short,role,game):
 sample=all_tracks()
 oldframes=np.r_[701:1277,1301:1398]
 receipt={'role':role,'inherited':digest(src),'frames':[[v['id'],a,a+v['frames']-1]for v,a,f in sample],
          'source':{o.name:o['source47']for o in O}}
 if not game:shadow(s,c,O)
 receipt['body']=finished_skin(s,c,O,sample,oldframes)
 receipt['layers']=garments(s,c,game,sample,oldframes)
 s['KeystoneVersion']='47';s['GeneralMotion']='17 本轮轨道与 673 帧旧片。三维支撑来自身体。'
 s.frame_set(2180);s.use_preview_range=True;s.frame_preview_start=2117;s.frame_preview_end=2241
 for f in [5,16,64,87,106,107,117,125]:s.timeline_markers.new('47 · F%03d'%f,frame=2116+f)
 # Geometry is shared, so edits in any inspection scene propagate to the main body.
 for i,label in enumerate(['身体与蒙皮','身体与贴身层']):
  t=bpy.data.scenes.new(f'47.{i+1} · '+label)
  t.frame_end=s.frame_end;t.render.fps=24
  for o in O[:i+1]:t.collection.objects.link(o)
  for o in [c,s.objects['Keystone'if game else'RIG_FEMEND']]+([]if game else[s.objects['47 · 运行姿态参考 156']]):
   t.collection.objects.link(o)
  t.frame_set(2180);t.use_preview_range=True;t.frame_preview_start=2117;t.frame_preview_end=2241
  t.world=s.world
 txt=bpy.data.texts.new('00 · V47 使用说明')
 txt.write('基石少女 V47   /   '+role+'\n\n当前主场景为完整着装。47.1 身体、47.2 身体与贴身层均共享原网格。新身体只包含颈根以下，面部单独保留。\n选「V47 · 通用形变」使用 01 姿态、02 接触和 03 关节增量，03 仅对身体与短裤生效。母版中手调原生骨架时将 00 运行蒙皮对齐与缓存 01、02、03 关闭，修改拓扑后必须重算。其他旧场景为历史参考。\n\n'+'\n'.join(f"{a}–{a+rec['frames']-1}　{rec['label']}"for rec,a,f in sample))
 dest=root/('基石少女-V47-'+role+'.blend')
 bpy.context.window.scene=s;s.frame_set(2180);bpy.context.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 receipt['sha256']=digest(dest);receipt['bytes']=dest.stat().st_size
 (here/('built47_'+short+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
 print('SAVED',dest,receipt['bytes'],flush=True)
if __name__=='__main__':
 for id in ['game','master']:
  if id in args():install(id=='game','probe'in args())

