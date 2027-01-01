import bpy, numpy as np,sys,json,runpy,collections,math
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]if args else 'draft'
def save(f,j):(v/(f+'.json')).write_text(json.dumps(j,ensure_ascii=False,indent=1),'utf8')
def module(n):return runpy.run_path(str(v/(n+'.py')))
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
O=s.objects;R=O['RIG_FEMEND'];view=bpy.context.view_layer
def update():
 view.update();return bpy.context.evaluated_depsgraph_get()
def points(o):
 x=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',x.ravel());return x.astype(float)
def world(o,x):
 W=np.array(o.matrix_world);return (x@W[:3,:3].T+W[:3,3])*1000.
def put(o,p):
 if o.data.shape_keys:
  for k,src in keyset[o.name]:
   k.data.foreach_set('co',np.ascontiguousarray(src+(p-loc[o.name]),'f').ravel())
  o.data.shape_keys.update_tag()
 o.data.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel());o.data.update()
def stat(x):
 d=np.linalg.norm(x,axis=1);return [float(d.mean()),float(np.percentile(d,95)),float(d.max()),int(d.argmax())]
A=module('arms/apply');rig=module('arms/rigid')
step=A['step'];norm=A['unit']
def mix(a,b,t):
 return norm({k:(1-t)*a.get(k,0)+t*b.get(k,0) for k in sorted(set(a)|set(b))})
pmx=[o.name for o in O if o.name.startswith('31 · ') and not o.hide_render]
assert len(pmx)==31
old=np.load(v/'start.npz');update()
for n in pmx:
 m=O[n].modifiers[0];assert m.type=='ARMATURE' and not m.show_render and not m.show_viewport;m.show_viewport=True
dg=update();save('direct',{n:stat(world(O[n],points(O[n].evaluated_get(dg)))-old[n])for n in pmx})
for n in pmx:O[n].modifiers[0].show_viewport=False
update()
report=module('fit/apply')['apply'](s);save('fit_actual',report)
rg=rig['make_rigid'](s,['DEF-'+k+'.'+side for side in 'LR' for k in ('Forearm_2','UpperArm_1','Foot','Knee_1')]+['DEF-Chest','DEF-Spine','DEF-RibCage','DEF-Shoulder.R'])
update()
print('Rigid',rg,flush=True)
save('aux',module('aux')['pivots'](s));update()
rows=A['weights'](s)
for n,w in list(rows.items()):
 rows[n]=[{(rg.get(k,k) if ('Forearm_2' in k and '内袖' not in n) or '肩袖吊扣' in n else k):v0 for k,v0 in row.items()}for row in w]
def upper(q):
 x,y,z=q
 base=A['shoulder'](q,'L' if x>=0 else 'R')
 return base
def trunk(q):
 x,y,z=q
 base=mix({'DEF-Spine':1},{'DEF-RibCage':1},step(1010,1125,z))
 base=mix(base,{'DEF-Chest':1},step(1110,1205,z))
 if z>1190:return mix(base,upper(q),step(1190,1240,z))
 if z>=992:return base
 low=1-step(785,992,z)
 left=step(-100,100,x)
 t=low*(.10+.75*step(35,-105,y))
 side=step(.38,.97,abs(x)/max(1,math.hypot(x,y)));front=step(20,-20,y)
 chain={}
 for c,cp in [('a',front*(1-side)),('b',(1-front)*(1-side)),('c',side)]:
  for lr,sign in [('L',left),('R',1-left)]:
   chain['DEF-clothes_yifu_'+c+'_1_jnt.'+lr]=cp*sign
 w=mix(mix(base,chain,.66*low),{'DEF-Thigh_1.L':left,'DEF-Thigh_1.R':1-left},t)
 lr=step(-64,64,x)
 return mix(w,{'DEF-Thigh_1.L':lr,'DEF-Thigh_1.R':1-lr},step(-30,-110,y)*step(967,840,z)*.43)
neck=module('arms/corner2')['neck']
def sole(q,side):
 x,y,z=q
 return mix(mix({'DEF-Knee_1.'+side:1},{'DEF-Knee_2.'+side:1},step(403,198,z)),{rg['DEF-Foot.'+side]:1},step(150,86,z))
def groups(o,P):
 # linked pieces with coincident split seams
 index=list(range(len(P)));seen={}
 def root(i):
  while i!=index[i]:i=index[i]
  return i
 for i,q in enumerate(P.round(3)):
  j=seen.setdefault(tuple(q),i);index[root(i)]=root(j)
 for e in o.data.edges:
  i,j=e.vertices;index[root(i)]=root(j)
 g=collections.defaultdict(list)
 for i in range(len(P)):g[root(i)].append(i)
 return list(g.values())
seam='35 · 肩缝 · 肩袖与开襟内侧衔接'
names=sorted(set(pmx)|set(rows)|{seam});loc={n:points(O[n])for n in names};P={n:world(O[n],loc[n])for n in names}
for n in pmx:
 if n in rows:continue
 side=n[-1]
 if '及膝袜' in n:rows[n]=[sole(q,side)for q in P[n]]
 elif '皮鞋' in n or '袜侧' in n or '银星胸针' in n or '领缘肩扣' in n:
  k='Foot.'+('L' if '.L' in n else 'R') if '皮鞋' in n else 'Knee_1.'+side if '袜侧'in n else 'Chest' if '银星' in n else 'Shoulder.R'
  rows[n]=[{rg['DEF-'+k]:1}]*len(P[n])
 elif '挂领刺绣' in n or '立领' in n:rows[n]=[neck(q)for q in P[n]]
 elif '双折领巾' in n or '蓝缎' in n:
  pivot='V36-Ribbon' if '蓝缎' in n else 'V36-Scarf.L' if '右叶' in n else 'V36-Scarf.R'
  rows[n]=[mix(mix(trunk(q),{rg['DEF-Chest']:1.},step(1100,1220,q[2])),{pivot:1},.72*step(1250,1140,q[2])) for q in P[n]]
 elif '侧腰' in n or '斜襟' in n or '铆钉' in n:
  a=[None]*len(P[n])
  for ids in groups(O[n],P[n]):
   q=P[n][ids].mean(axis=0)
   w=trunk(q)
   for i in ids:a[i]=w
  rows[n]=a
 else:rows[n]=[trunk(q)for q in P[n]]
sources=[n for n in pmx if any(t in n for t in ['连肩长袖','钴蓝开襟','肩部翻领','立领'])]
refs=[(n,i) for n in sources for i in range(len(P[n]))]
kd=KDTree(len(refs))
for j,(n,i) in enumerate(refs):kd.insert(Vector(P[n][i]),j)
kd.balance();joins=[];rows[seam]=[]
for i,q in enumerate(P[seam]):
 _,j,d=kd.find(Vector(q));n,k=refs[j]
 joins.append([i,n,k,d]);rows[seam].append(mix(rows[n][k],trunk(q),step(.25,6,d)))
save('seams',joins)
normals={};keyset={};dg=update()
for n in names:
 o=O[n];me=o.data
 assert len(o.users_scene)==1 and me.users==1,n
 if me.shape_keys:
  keyset[n]=[(k,np.array([a.co[:]for a in k.data]))for k in me.shape_keys.key_blocks]
  W=np.array(o.matrix_world.inverted());loc[n]=old[n]*.001@W[:3,:3].T+W[:3,3];P[n]=old[n]
 if me.has_custom_normals:
  c=np.empty((len(me.loops),3),'f');me.corner_normals.foreach_get('vector',c.ravel());ix=np.empty(len(c),'i');me.loops.foreach_get('vertex_index',ix);normals[n]=(c,ix)
 o.vertex_groups.clear()
 keys=sorted(set(k for a in rows[n]for k in a))
 assert all(R.data.bones[k].use_deform for k in keys),n
 wg={k:o.vertex_groups.new(name=k)for k in keys}
 for i,a in enumerate(rows[n]):
  for k,t in a.items():wg[k].add([i],float(t),'REPLACE')
 mod=o.modifiers[0] if n in pmx else o.modifiers.new('skinning','ARMATURE')
 mod.name='36 · 同步蒙皮 / A 站姿逆解';mod.object=R;mod.vertex_group='';mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.use_deform_preserve_volume=False;mod.show_viewport=mod.show_render=True
 o['V36_binding']='A-space / inverse evaluated skin';o['V36_groups']=', '.join(keys)
a=O['双腿 · 原始轮廓']
for i,vert in enumerate(a.data.vertices):
 x,y,z=(a.matrix_world@vert.co)*1000
 if z>550:continue
 side='L' if x>0 else 'R'
 t=step(500,550,z)
 for g in vert.groups:
  vg=a.vertex_groups[g.group];vg.add([i],g.weight*t,'REPLACE')
 a.vertex_groups['DEF-Knee_1.'+side].add([i],1.-t,'ADD')
a.data.update()
skin=O['肩颈 · 挂领内侧']
for pt in skin.data.vertices:
 a=[(g.group,g.weight) for g in pt.groups];s0=sum(t for k,t in a)
 for k,t in a:skin.vertex_groups[k].add([pt.index],t/s0,'REPLACE')
update()
# Sample Blender's actual skin Jacobian including B-bone segments in the A pose
def eval_local():
 dg=update();return {n:points(O[n].evaluated_get(dg)) for n in names}
base=eval_local();J={}
for dim in range(3):
 for n in names:put(O[n],loc[n]+np.eye(3)[dim]*.001)
 now=eval_local()
 for n in names:
  if n not in J:J[n]=np.empty((len(loc[n]),3,3))
  J[n][:,:,dim]=(now[n]-base[n])*1000.
inv={n:np.linalg.inv(J[n])for n in names}
X={n:loc[n].copy()for n in names}
for j in range(6):
 for n in names:
  X[n]+=np.einsum('ijk,ik->ij',inv[n],loc[n]-base[n]);put(O[n],X[n])
 base=eval_local()
 delta=max(stat((base[n]-loc[n])*1000)[2] for n in names);print('A solver',j,delta,flush=True)
 if delta<.0006:break
assert delta<.05
for n,(c,ix) in normals.items():
 q=np.einsum('ijk,ij->ik',J[n][ix],c);q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9);O[n].data.normals_split_custom_set(q.tolist());O[n].data.update()
save('shoulder',module('arms/patch')['apply'](s))
attachments={}
for o in O:
 if o.name.startswith(('33 · 胸针榫座','33 · 银星冠片','腰袢座 · ')):
  mat=o.matrix_world.copy();k=rg['DEF-Chest' if o.name.startswith('33')else 'DEF-Spine'];o.parent=R;o.parent_type='BONE';o.parent_bone=k
  pb=R.pose.bones[k]
  o.matrix_parent_inverse=(R.matrix_world@pb.matrix@Matrix.Translation((0,pb.bone.length,0))).inverted()
  o.matrix_basis=mat;attachments[o.name]=k
update()
save('bind',dict(rigid=rg,attachments=attachments,objects=names,normals=list(normals),precondition={n:stat(X[n]*1000-loc[n]*1000)for n in names}))
np.savez(v/'target.npz',**P)
save('tip',module('hair')['apply'](s))
save('pants',module('fit/pants')['apply'](s))
motion=module('motion/apply')['apply'](s)
motion['adjustment']=module('motion/fixrest')['apply'](s);save('motion',motion)
s.name='01 · V36 基石少女 · A 站姿与绑定测试'
s.frame_set(1);update()
s['V36']='01 正式蒙皮 • 第 1 / 385 帧标准站姿 • 24 fps • 仅此场景更新'
s['V36_Source']='V35 01 / FEMEND / 白毛少女 PMX · 宁嗲我叫那路多 · 个人学习限定'
t=bpy.data.texts.new('00 · V36 使用与验收.txt');t.use_module=False
t.write('基石少女 V36   |   01 场景   |   24 fps\n第 1、385 帧为标准站姿。动作在 RIG_FEMEND，保留头部骨架与表情控制。\n建议编辑前复制测试动作。不要直接切换到骨架 REST，A 站姿包含原控制器偏置。\n肩颈 · 挂领内侧 的 36 键与当前内搭配套，请保持 1。原 31W 权重与物理资料保留在文本中。\n新设四个光羽支点和三枚领巾飘带支点，银发 36.Spring 分区用于后续动态。\n衣装 白毛少女 / 宁嗲我叫那路多。个人学习研究限定，遵守原使用说明。\n其余场景仅作历史参考。侧发以双侧手肘相对肩高触发让位键，未开启布料、发束或光羽模拟。\n\n'+'\n'.join(str(f)+'   '+motion['labels'][n]for n,f in motion['frames'].items()))
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//render/V36_';s.render.use_persistent_data=False
bpy.ops.wm.save_as_mainfile(filepath=str(v/(tag+'.blend')),compress=True,relative_remap=False)
print('SAVED',tag,flush=True)
