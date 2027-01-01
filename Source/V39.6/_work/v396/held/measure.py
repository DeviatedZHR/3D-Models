"""Evaluated, full-resolution, two-sided contact audit in world millimetres. Each triangle from
a palm/forearm mesh is classified by its three corners' combined DEF weight, not by visibility.
No change to pose, weights or structure. Use Blender --disable-autoexec, including on held data."""
from pathlib import Path
import bpy,sys,json,hashlib,runpy,time,os,subprocess
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;cur=p.parent;old=p.parents[1]/'v395';hold=old/'arm/hold'
clips={'turnleft':(701,782),'sit32':(911,964),'rise32':(911,961),'wavefull':(701,858),'speed396':(701,773)}
def source(n):return (p if n=='speed396' else hold)/('final_'+n+'.blend')
def sha(path):
 with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def emit(name,d):
 (p/(name+'.json')).write_text(json.dumps(d,ensure_ascii=False,default=float,indent=1),'utf8')
def fetch(name):return json.loads((p/(name+'.json')).read_text('utf8'))
def open_scene(n):
 bpy.ops.wm.open_mainfile(filepath=str(source(n)),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda sc:sc.name);bpy.context.window.scene=s
 a,b=clips[n];s.frame_set(a);bpy.context.view_layer.update()
 assert s.frame_start==a and s.frame_end==b,(n,s.frame_start,s.frame_end)
 return s
def mask(o,dg,tris):
 e=o.evaluated_get(dg)
 weights=np.zeros((len(e.data.vertices),3),'f')
 index={g.index:(2 if 'Finger' in g.name else 1 if 'Wrist' in g.name or '腕' in g.name else 0)for g in o.vertex_groups}
 for v in e.data.vertices:
  for g in v.groups:weights[v.index,index[g.group]]+=g.weight
 return weights[tris].sum(1).argmax(1)
def audit(s,n,alias):
 dg=bpy.context.evaluated_depsgraph_get()
 a,b=clips[n]
 keys=['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 阔口袖筒.L','31 · 阔口袖筒.R','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 钴蓝','31 · 挂颈内裙','31 · 侧裙','31 · 左叶','31 · 右叶','31 · 蓝缎','31 · 银星胸针','31 · 侧腰银星','31 · 袖箍与星扣.L','31 · 袖箍与星扣.R','31 · 白色内袖.L','31 · 白色内袖.R','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底','31 · 肩部翻领','银发 · 11 主体','S_actor_endminf_face','38 · 座垫','31 · 及膝袜.L','31 · 及膝袜.R']
 O=[next(o for o in s.objects if o.name.startswith(k))for k in keys];J=[k+'.'+h for k in ('Wrist','UpperArm','Forearm','Thigh','Shoulder')for h in 'LR']+['Spine','Neck','Chest']
 R=s.objects['RIG_FEMEND'];pb=R.pose.bones; F={};kind={}
 for i,o in enumerate(O):
  if i==23:continue
  fs=o.evaluated_get(dg).data.loop_triangles
  ids=np.empty((len(fs),3),'i');fs.foreach_get('vertices',ids.ravel());F[i]=ids.tolist()
  if i<2:kind[i]=mask(o,dg,ids)
 def geo(i):
  e=O[i].evaluated_get(dg);W=np.array(e.matrix_world)
  x=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',x.ravel());return 1000*(x@W[:3,:3].T+W[:3,3])
 def overlap(i,j):
  if (bb[i][1]<bb[j][0]).any()or(bb[i][0]>bb[j][1]).any():return []
  for k in (i,j):
   if k not in trees:trees[k]=BVHTree.FromPolygons(X[k].tolist(),F[k],all_triangles=True)
  return trees[i].overlap(trees[j])
 def inc(key,num):
  if num:cnt[key]=cnt.get(key,0)+int(num)
 def group(label,left,right):
  for i in left:
   for j in right:inc(label,len(overlap(i,j)))
 shoes={};rows=[]
 for f in range(a,b+1):
  s.frame_set(f)
  xyz=np.array([R.matrix_world@pb[j].head for j in J])*1000.
  X={i:geo(i) for i in F};bb={i:(x.min(0),x.max(0))for i,x in X.items()}
  trees={};cnt={}
  for i in (0,1):
   for j in (2,3):
    pairs=overlap(i,j)
    if not pairs:continue
    num=np.bincount(kind[i][np.array(pairs)[:,0]],minlength=3)
    lab=('leg' if j==2 else 'under')
    inc('body',len(pairs));inc('body_'+'LR'[i],len(pairs));inc(lab,len(pairs))
    for part,q in zip(('arm','palm','digit'),num):inc(part+'_'+lab,q)
  group('hands',[0],[1]);group('hand_pan',[0,1],[8,9,10]);group('cuff_pan',[4,5],[8,9,10]);group('sleeve_pan',[6,7],[8,9,10]);group('leg_pan',[2,3],[8,9,10])
  group('scarf',[0,1,4,5],[11,12,13]);group('fitting',[0,1,4,5],[14,15]);group('wrist_hardware',[16,17],[8,9,10]);group('liner',[18],[6]);group('liner',[19],[7]);group('sock',[0,1],[26,27])
  if n in ('sit32','rise32'):group('seat',[25],[2,3,8,9,10])
  group('face',[24],[0,1,4,5,6,7,22])
  # Exact hair tree if near. The local transform is handled in metres to match Blender.
  ho=O[23].evaluated_get(dg);inv=np.array(ho.matrix_world.inverted());hair=None
  box=np.array(ho.bound_box)@np.array(ho.matrix_world)[:3,:3].T+np.array(ho.matrix_world)[:3,3]
  lo=box.min(0)*1000;hi=box.max(0)*1000
  for i in (0,1,4,5,6,7,22):
   if (bb[i][1]<lo).any()or (bb[i][0]>hi).any():continue
   if hair is None:hair=BVHTree.FromObject(O[23],dg)
   tree=BVHTree.FromPolygons((X[i]@inv[:3,:3].T*.001+inv[:3,3]).tolist(),F[i],all_triangles=True)
   inc('hair_collar' if i==22 else 'hair',len(hair.overlap(tree)))
  sole=[]
  for i in [20,21]:
   pt=X[i];prev=shoes.get(i);shoes[i]=pt
   dist=None
   if prev is not None:
    touch=(abs(pt[:,2])<3)&(abs(prev[:,2])<3)
    if np.any(touch)and np.linalg.norm(np.ptp(pt[touch,:2],axis=0))>90:dist=round(float(np.median(np.linalg.norm((pt-prev)[touch,:2],axis=1))),5)
   sole.append([round(float(pt[:,2].min()),4),dist])
  rows.append(dict(frame=f,cuts=cnt,joints=xyz.round(4).tolist(),feet=sole,sticky=round(float(pb['Properties_Character_Human']['ShoulderSticky.L']),5)))
  if f%40==0:print(alias,n,f,cnt,'seconds',round(time.monotonic()-zero,2),flush=True)
 d=dict(name=n,version=alias,frames=len(rows),first=a,last=b,source_hash=sha(source(n)),groups={i:O[i].name for i in range(len(O))},joints=J,rows=rows)
 emit(alias+'_'+n,d);return d
if __name__=='__main__':
 zero=time.monotonic();args=sys.argv[sys.argv.index('--')+1:]
 for n in args or clips:
  print('audit baseline',n,flush=True)
  s=open_scene(n)
  audit(s,n,'D')

