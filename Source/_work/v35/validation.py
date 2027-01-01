import bpy,numpy as np,json,hashlib,sys,collections,os
from pathlib import Path
from mathutils.bvhtree import BVHTree
v=Path(__file__).resolve().parent
paths=[Path(a).resolve()for a in sys.argv[sys.argv.index('--')+1:]]

def sha(x):return hashlib.sha256(x).hexdigest()
def check(path):
 assert not bpy.context.preferences.filepaths.use_scripts_auto_execute and not bpy.app.online_access
 bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
 S=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=S;bpy.context.view_layer.update()
 weak=collections.Counter()
 for block in bpy.data.user_map():
  w=getattr(block,'library_weak_reference',None)
  if w:weak[w.filepath]+=1
 paths=collections.Counter(bpy.utils.blend_paths(absolute=False,packed=False))
 deps=list(paths-weak);imgs=[]
 for im in bpy.data.images:
  if im.source=='FILE':
   assert im.packed_file and im.size[0]>0,im.name
   imgs.append([im.name,list(im.size),sha(im.packed_file.data)])
 print('EXTERNAL',deps,len(imgs),flush=True)
 bpy.ops.file.report_missing_files()
 R=S.objects['RIG_FEMEND']
 pose=[(q.name,np.round(np.array(q.matrix),6).tolist(),np.round(np.array(q.bone.matrix_local),6).tolist())for q in R.pose.bones]
 pose0=[(q.name,np.round(np.array(q.bone.matrix_local),7).tolist(),q.parent.name if q.parent else None) for q in R.pose.bones]
 mod={q.name:np.array(q.matrix_basis).round(6).tolist()for q in R.pose.bones};Dg=bpy.context.evaluated_depsgraph_get()
 kept=[];geom={};keys={};records={};verified={}
 for ob in S.objects:
  name=ob.name


  if ob.type!='MESH':continue
  m=ob.data;D=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',D)
  geom[name]=sha(D.tobytes())
  if name.startswith(('S_actor_endminf_face','眼睫 · 13','银发 · 11 主体','轮廓 · 下颌','眉毛','肩颈 · 挂领内侧'))and not ob.hide_render:
   ev=ob.evaluated_get(Dg);me=ev.to_mesh()
   P=np.empty((len(me.vertices),3),'f');me.vertices.foreach_get('co',P.ravel());W=np.array(ev.matrix_world);ev.to_mesh_clear()
   verified[name]=[len(P),sha((1000*(P@W[:3,:3].T+W[:3,3])).round(4).tobytes())]
  if m.shape_keys:
   for t in m.shape_keys.key_blocks:
    t.data.foreach_get('co',D);keys[name+' / '+t.name]=sha(D.tobytes())+str(round(t.value,6))
  if name.startswith(('31 · ','视频补件')):
   u=np.empty(len(m.loops)*2,'f')
   if m.uv_layers.active:m.uv_layers.active.data.foreach_get('uv',u)
   else:u.fill(0)
   w=sha(str([[(g.group, round(g.weight,7))for g in point.groups] for point in m.vertices]).encode())
   F=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',F)
   records[name]={'UV':sha(u.tobytes()),'weights':w,'topo':sha(F.tobytes())}
 return {'sha256':sha(path.read_bytes()),'scene':S.name,'scene_list':{l.name:len(l.objects)for l in bpy.data.scenes},'other_scene_names':{l.name:sha(json.dumps(sorted(o.name for o in l.objects),ensure_ascii=False).encode())for l in bpy.data.scenes if l!=S},'ext':deps,'weak_metadata':sum(weak.values()),'linked_libraries':len(bpy.data.libraries),'images':imgs,'autorun':len([t for t in bpy.data.texts if t.use_module]),'bones':len(pose),'bone_signature':sha(json.dumps(pose0).encode()),'pose_controls':mod,'evaluated_face':verified,'retained_meshes':geom,'shape_keys':keys,'outfit':records,'actions':len(bpy.data.actions)}
a,b=map(check,paths);result={'V34':a,'V35':b,'differences':{}}
for k in ['evaluated_face','pose_controls','other_scene_names','retained_meshes','shape_keys','outfit']:
 d=[name for name in a[k] if a[k][name]!=b[k].get(name)]
 print(k,len(a[k]),'diff',len(d),d[:3]);result['differences'][k]=d
print('BONES',a['bone_signature']==b['bone_signature'],a['bones'],b['bones'],flush=True)
(v/'preservation.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
assert not b['ext'] and b['linked_libraries']==0 and len(b['images'])==4 and a['bone_signature']==b['bone_signature']
assert not result['differences']['other_scene_names'] and not result['differences']['outfit'] and a['images']==b['images']
d=result['differences']
assert len(d['evaluated_face'])==1 and d['evaluated_face'][0].startswith('银发 · 11 主体')
assert not d['shape_keys'] and not d['pose_controls']
assert all(x.startswith('31 · ')for x in d['retained_meshes'])
assert len(set(b['shape_keys'])-set(a['shape_keys']))==1
assert len(set(b['retained_meshes'])-set(a['retained_meshes']))==2
assert all(n.startswith(('35 · 安全裤','35 · 肩缝')) for n in set(b['retained_meshes'])-set(a['retained_meshes']))
print('V35 REOPEN PASS',flush=True)
