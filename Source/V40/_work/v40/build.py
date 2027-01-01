from pathlib import Path
import sys,json,bpy,numpy as np,math,time
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parent
src=sys.argv[-1];npz=np.load(p/(src+'.npz'));L=json.loads((p/'mesh.json').read_text('utf8'))
sv=json.loads((p/'survey.json').read_text('utf8'));H=np.load(p/'motion.npz')
bpy.ops.wm.open_mainfile(filepath=str(p/'base.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.name='40 | Keystone · Game · LOD0'
bones=npz['names'].tolist();parents=dict(zip(bones,npz['par'].tolist()));bones=['Root']+bones
rig=bpy.data.objects.new('Keystone',bpy.data.armatures.new('Keystone_Deform'));s.collection.objects.link(rig)
def focus(o):
 bpy.context.view_layer.objects.active=o;o.select_set(True)
focus(rig);bpy.ops.object.mode_set(mode='EDIT')
e=rig.data.edit_bones
rests=np.concatenate((np.eye(4)[None],npz['rest']))
for n,l,q in zip(bones,[.08,*npz['length']],rests):
 b=e.new(n);b.head=Vector(q[:3,3]);b.tail=b.head+Vector(q[:3,1])*max(l,.005);b.align_roll(Vector(q[:3,2]))
for n,b in parents.items():e[n].parent=e[b]
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=False;rig.data.display_type='STICK'
rest=np.array([np.array(rig.data.bones[n].matrix_local)for n in bones])
print('rest matrix',np.max(abs(rest-rests)),flush=True)
N=len(bones);P=np.array([0]+[bones.index(parents[n])for n in bones[1:]])
def trans(seq):
 q=np.repeat(np.eye(4)[None],len(seq),axis=0);i=bones.index('DEF-Spine')-1
 q[:,:2,3]=seq[:,i,:2,3]-rests[i+1,:2,3]
 W=np.concatenate((q[:,None],seq),axis=1)@np.linalg.inv(rests)@rest
 B=np.linalg.inv(rest)@rest[P]@np.linalg.inv(W[:,P])@W;B[:,0]=W[:,0]
 return B
C=trans(npz['pose']);G=trans(npz['hold'])
B=np.concatenate([np.repeat(np.eye(4)[None,None],N,axis=1),C,np.repeat(np.eye(4)[None,None],N,axis=1),G],axis=0)
F=np.r_[700,np.arange(701,1277),1277,np.arange(1301,1301+len(G))].astype('f')
def curve(host,prop,fs,vs,index=-1):
 host.keyframe_insert(prop,index=index,frame=int(fs[0]))
 q=host.id_data;ad=q.animation_data
 ch=ad.action.layers[0].strips[0].channelbag(ad.action_slot);fc=ch.fcurves.find(host.path_from_id(prop) if host!=q else prop,index=max(index,0))
 pts=fc.keyframe_points;pts.add(len(fs)-1);pts.foreach_set('co',np.ascontiguousarray(np.stack([fs,vs],1),'f').ravel())
 val=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 pts.foreach_set('interpolation',np.full(len(fs),val,dtype='i'));fc.update()
def anim():
 for j,n in enumerate(bones):
  b=rig.pose.bones[n];b.rotation_mode='QUATERNION'
  q=np.array([Matrix(x.tolist()).to_quaternion()[:] for x in B[:,j]])
  signs=np.sign((q[1:]*q[:-1]).sum(1));signs[signs==0]=1;q[1:]*=np.cumprod(signs)[:,None]
  for k,t in enumerate(B[:,j,:3,3].T):
   if abs(t).max()>1.e-7:curve(b,'location',F,t,k)
  for k,t in enumerate(q.T):
   if np.ptp(t)>1.e-7:curve(b,'rotation_quaternion',F,t,k)
anim()
rig.animation_data.action.name='Keystone40 · Take + independent'
print('animation done',flush=True)
X=json.loads((p/'helpers.json').read_text('utf8'))
for name in ['37 · 头部光照基准','发丝光带 · 坐标']:
 o=s.objects.get(name)
 if o:
  o.parent=rig;o.parent_type='BONE';o.parent_bone='DEF-Head';o.matrix_parent_inverse=Matrix.Identity(4);s.frame_set(1);bpy.context.view_layer.update();o.matrix_world=Matrix(X[name]);o.hide_set(True)
ctrl=s.objects['37 · 表情与视线'];ctrl.hide_set(True)
part=[];rels={}
for z,entry in L.items():
 i=int(z);o=s.objects[entry[0]];o.parent=rig;o.matrix_parent_inverse=Matrix.Identity(4)
 o['Source']=sv[i]['n'];o.vertex_groups.clear();wi=npz[z+'i'];wt=npz[z+'w']
 for idx in np.unique(wi[wt>0]):
  g=o.vertex_groups.new(name=bones[idx+1]);v,m=np.where((wi==idx)&(wt>.000001));vals=wt[v,m]
  if (vals>.99999).all():g.add(v.tolist(),1.,'REPLACE')
  else:
   for a,c in zip(v.tolist(),vals.tolist()):g.add([a],c,'REPLACE')
 K=[]
 if z+'k' in npz:
  o.shape_key_add(name='Basis',from_mix=False)
  x=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',x.ravel())
  for key,delta,seq in zip(npz[z+'k'],npz[z+'d'],npz[z+'c']):
   k=o.shape_key_add(name=str(key),from_mix=False)
   k.data.foreach_set('co',np.ascontiguousarray(x+delta,'f').ravel());K.append(str(key))
   k.slider_min=-1.2 if key.startswith('Fit')else 0;k.slider_max=1.2;k.value=0.0
   if np.max(abs(seq))>.00001:
    curve(k,'value',F[:578],np.r_[0.,seq,0.])
  rels[o.name]=K
 mo=o.modifiers.new('Skin','ARMATURE');mo.object=rig
 part.append(o)
print('skin done',len(part),sum(len(k) for k in rels.values()),flush=True)
(p/'shapes.json').write_text(json.dumps(rels,indent=1))
# Replace stale references on shader coordinate nodes, keep original data on mesh.
for tree in [m.node_tree for m in bpy.data.materials if m.use_nodes]+list(bpy.data.node_groups):
 if not tree:continue
 for node in tree.nodes:
  if hasattr(node,'object')and node.object and node.object.name==sv[538]['n']:node.object=s.objects['Game_0538']
for n in list(bpy.data.objects):
 if n not in part and n.type=='MESH'and not n.name.startswith('38 · '):bpy.data.objects.remove(n,do_unlink=True)
for t in list(bpy.data.scenes):
 if t!=s:bpy.data.scenes.remove(t)
bpy.data.orphans_purge(do_recursive=True)
s.frame_start=701;s.frame_end=1276;s.frame_set(1)
for f,n in [(1,'A • bind'),(701,'Full take'),(719,'Wave'),(813,'Bow'),(900,'Sit'),(965,'Support'),(1029,'Rise'),(1092,'Walk'),(1301,'Holdout · shuffle 97f')]:s.timeline_markers.new(n,frame=f)
rig.hide_set(True)
for o in s.objects:
 if o.type in ('LIGHT','EMPTY'):o.hide_set(True)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=True
tx=bpy.data.texts.new('00 · V40 阅读');tx.write('V39.6 E 同源游戏化资产 | 01 A 站姿，701–1276 主动作，1301–1397 独立录制回归。Keystone 单骨架，视口隐藏骨架显示，修改器保持启用。Game_0010 面部，0422 / 0423 睫毛。Fit_ 为有符号残差修正。独立测试不播放主片形态键。原始 PMX 白毛少女 · 宁嗲我叫那路多。仅限个人学习，禁止公开分发。')
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  c=a.spaces.active;c.overlay.show_overlays=False;c.region_3d.view_distance=2.55;c.region_3d.view_location=Vector((0,0,.87));c.region_3d.view_rotation=(.707107,.707107,0,0);c.region_3d.view_perspective='ORTHO';c.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(p/(src+'.blend')),compress=True,relative_remap=False)
bpy.ops.file.report_missing_files()
