from pathlib import Path
import numpy as np,json,bpy,sys,time
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]; tag=args[0]
source=p.parents[2]/"基石少女-V39.6-分层接触.blend" if tag=='E' else p/(args[1]+'.blend')
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
def pick(prefix):return next(x for x in s.objects if x.name.startswith(prefix))
cl=['阔口袖筒.L','阔口袖筒.R','连肩长袖.L','连肩长袖.R','白色内袖.L','白色内袖.R','钴蓝','挂颈内裙','侧裙','左叶','右叶','蓝缎','袖箍与星扣.L','袖箍与星扣.R','下摆铆钉']
objs=[pick('31 · '+n)for n in cl]+[pick(n)for n in ['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 肩部翻领','31 · 及膝袜.L','31 · 及膝袜.R','38 · 座垫','31 · 斜襟','31 · 侧腰','31 · 银星胸','肩颈 · 挂领','31 · 立领']]
def geo(o):
 e=o.evaluated_get(dg);m=e.data;a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return (a@W[:3,:3].T+W[:3,3])*1000
def tri(o):
 m=o.evaluated_get(dg).data;a=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',a.ravel());return a
F=[tri(o)for o in objs];fl=[a.tolist() for a in F];B=s.objects['RIG_FEMEND'].pose.bones
def comb(a,b):return [(i,j)for i in a for j in b]
g=[6,7,8];body=[17,18,20,21]
checks={**{n+q:comb([k+h],g)for n,k in [('hand',15),('cuff',0),('long',2),('white',4)]for h,q in enumerate('LR')},'trim':comb([15,16,0,1,2,3],[14]),'clasp':comb([12,13],g+[9,10,11]),'vertical':comb([15,16,0,1,2,3],[23,24,25]),'neck':comb([15,16,0,1,2,3],[9,10,11]),'inner':[(2,4),(3,5)],'chair':comb([22],body+g+[14]),'skirt_skin':comb(g+[14],body),'sleeve_skin':comb(range(6),body),'hand_skin':comb([15,16],body),'palms':[(15,16)],'coat_neck':comb([6],[26,27])}
doc={'groups':checks,'names':[o.name for o in objs],'frames':{}};times=[];ts=time.perf_counter()
for t in (list(range(701,1277))if len(args)<3 else list(map(int,args[2:]))):
 s.frame_set(t);x=[geo(o)for o in objs];bb=[(q.min(0),q.max(0))for q in x]
 cache={};frame={};detail={};W=[np.array(B['Wrist.'+h].matrix)for h in 'LR']
 def tree(i):
  if i not in cache:cache[i]=BVHTree.FromPolygons(x[i].tolist(),fl[i],all_triangles=True)
  return cache[i]
 for k,pairs in checks.items():
  total=0;cuts=[]
  for i,j in pairs:
   if (bb[i][0]>bb[j][1]).any()or(bb[j][0]>bb[i][1]).any():continue
   hit=tree(i).overlap(tree(j))
   if not hit:continue
   total+=len(hit);detail[f'{i}-{j}']=len(hit)
   if k.startswith('hand') and j in g:
    u=F[i][np.array(hit)[:,0]];w=W[i-15]
    z=(x[i][u]-w[:3,3]*1000)@w[:3,1];cuts.append(z)
  frame[k]=total
  if k in ('handL','handR'):
   z=np.concatenate(cuts)if cuts else np.empty((0,3))
   frame['wrist'+k[-1]]=[int((v>15).sum()) for v in [z.max(1),z.mean(1),z.min(1)]]
 frame['J']=[(np.array(B[n].head)*1000).round(4).tolist()for n in ['Wrist.L','Wrist.R','Forearm.L','Forearm.R','Spine','Neck','IK-Foot.L','IK-Foot.R']]
 frame['parts']=detail; doc['frames'][t]=frame
 if t%50==0:
  print(t,round(time.perf_counter()-ts,2),flush=True);(p/(tag+'.json')).write_text(json.dumps(doc,ensure_ascii=False),'utf8')
(p/(tag+'.json')).write_text(json.dumps(doc,ensure_ascii=False),'utf8')
