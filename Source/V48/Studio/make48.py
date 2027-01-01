"""Bind the common editable surface and install V48 on independent V47 copies."""
from pathlib import Path
import sys, bpy, json, hashlib, numpy as np, time, gzip, gc
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from assemble import root,rig,unpack,cols,names
import pack48 as pack,extra48,extra47,tracks
def digest(file):
 with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
skin='47 · 连续基础身体'
under='47 · 安全裤与翻边'
prop='03 · 关节平滑与接触'
def all_tracks():
 rows=[dict(**c,folder='Motion')for c in tracks.clips]+extra47.clips+extra48.clips
 starts=tracks.spans()+extra47.spans()+extra48.spans()
 return [(c,start,root/'SolverOutput')for c,start in zip(rows,starts)]
def clean(o):
 for m in list(o.modifiers):
  if m.name.startswith(('47 · 01','47 · 02','47 · 03')):
   g=m.node_group
   table=[n.inputs['Object'].default_value for n in g.nodes if n.bl_idname=='GeometryNodeObjectInfo']
   o.modifiers.remove(m)
   if g.users==0:bpy.data.node_groups.remove(g)
   for a in table:
    if a and a.users==0:
     data=a.data;bpy.data.objects.remove(a)
     if not data.users:bpy.data.meshes.remove(data)
 for att in ('c4701','c4702','c4703'):
  if o.data.attributes.get(att):o.data.attributes.remove(o.data.attributes[att])
def install(game,probe=False):
 role='游戏运行版'if game else'制作母版';short='game' if game else'master'
 src=next((root.parent/'V47').glob('*'+role+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 s.name=('40 · V48 游戏运行版' if game else '01 · V48 制作母版')
 s.frame_set(1)
 c=s.objects['V47 · 通用形变'];c.name=pack.CONTROL
 c[prop]=1.;c.id_properties_ui(prop).update(min=0,max=1,default=1,description='姿态计算的表面增量，包含旧片段。')
 O=[s.objects[n]for n in (['Game_0972','Game_0973']if game else [skin,under])]
 for o in O:clean(o)
 print('NEW',role,[(o.name,len(o.data.vertices),len(o.data.polygons),len(o.vertex_groups))for o in O],flush=True)
 extra48.extend(s,game)
 if not game:extra48.extend(s,True,True)
 print('EXTRA',s.frame_end,flush=True)
 if probe:
  for t in [1,701,2180,2451,s.frame_end]:
   s.frame_set(t);bpy.context.view_layer.update()
   print('frame',t,[np.array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).bound_box).mean(0) for o in O],flush=True)
  return
 finish(s,c,O,src,short,role,game)
def args():
 return sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else ['master','game']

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
  clean(o)
 for desc,layer in [(pack.GT,'pose'),(pack.GS,'collision')]:
  r=receipt[layer]={}
  blocks={}
  for rec,start,folder in sample:
   path=folder/(rec['id']+'-'+layer+'.gz')
   blocks[rec['id']]=list(unpack(path))
  old=list(unpack(root/'SolverOutput/legacy-overlay.gz'))if layer=='collision'else[]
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
 receipt['body']=finished_skin(s,c,O,sample,oldframes)
 receipt['layers']=garments(s,c,game,sample,oldframes)
 s['KeystoneVersion']='48';s['GeneralMotion']='17 原轨与 673 旧帧，过头、腕部对照等追加在末尾。'
 for t in bpy.data.scenes:
  if t.name.startswith(('47.1','47.2')):
   t.name=t.name.replace('47.','48.');t.frame_end=s.frame_end;t.frame_set(2180)
 txt=bpy.data.texts.new('00 · V48 使用说明')
 txt.write('基石少女 V48   /   '+role+'\n\n当前主场景为完整着装。48.1 身体、48.2 身体与贴身层均共享原网格。新身体只包含颈根以下，面部单独保留。\n选「V48 · 通用形变」使用 01 姿态、02 接触和 03 关节增量，03 仅对身体与短裤生效。母版中手调原生骨架时将 00 运行蒙皮对齐与缓存 01、02、03 关闭，修改拓扑后必须重算。其他旧场景为历史参考。腕部实验只作用于运行对齐通道，母版原生控制器保留未调整的动捕。\n\n'+'\n'.join(f"{a}–{a+rec['frames']-1}　{rec['label']}"for rec,a,f in sample))
 dest=root/('基石少女-V48-'+role+'.blend')
 bpy.context.window.scene=s;s.frame_set(2180);bpy.context.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
 receipt['sha256']=digest(dest);receipt['bytes']=dest.stat().st_size
 (here/('built48_'+short+'.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),'utf8')
 print('SAVED',dest,receipt['bytes'],flush=True)
if __name__=='__main__':
 for id in ['game','master']:
  if id in args():install(id=='game','probe'in args())

