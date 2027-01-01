"""Read the evaluated rig. No modifier is bypassed. Units in the cache are mm."""
from pathlib import Path
import bpy,numpy as np,json,sys
cl=['阔口袖筒.L','阔口袖筒.R','连肩长袖.L','连肩长袖.R','白色内袖.L','白色内袖.R','钴蓝','挂颈内裙','侧裙','左叶','右叶','蓝缎','袖箍与星扣.L','袖箍与星扣.R','下摆铆钉']
def sample(s,start,end,filename):
 def pick(n):return next(o for o in s.objects if o.name.startswith(n))
 b=s.objects['RIG_FEMEND'];B=b.pose.bones;props={}
 objs=[pick('31 · '+n) for n in cl]+[pick(i)for i in ['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全','31 · 肩部翻领','31 · 及膝袜.L','31 · 及膝袜.R']]
 props['names']=[o.name for o in objs]
 s.frame_set(1)
 bones=[]
 for i,o in enumerate(objs[:15]):
  wg=[]
  for a in o.data.vertices:
   wg.append([(o.vertex_groups[t.group].name,t.weight) for t in a.groups if t.weight>1.e-6 and (z:=B.get(o.vertex_groups[t.group].name)) and z.bone.use_deform])
  for w in wg:
   for n,wt in w:
    if n not in bones:bones.append(n)
  ni=np.zeros((len(wg),max(map(len,wg))),int);wi=np.zeros_like(ni,dtype='f')
  for k,w in enumerate(wg):
   for j,(n,wt)in enumerate(w):ni[k,j]=bones.index(n);wi[k,j]=wt
  props[f'I{i}']=ni;props[f'W{i}']=wi/np.maximum(wi.sum(1,keepdims=True),.000001)
  print(i,o.name,len(wg),wi.sum(1).min(),o.modifiers[0].use_deform_preserve_volume,flush=True)
 js=[n+'.'+h for h in 'LR' for n in ('Wrist','Forearm','UpperArm','Thigh','Shin')]+['Spine','Chest','Neck']
 coords=[];heads=[];mats=[];times=list(range(start,end+1));dg=bpy.context.evaluated_depsgraph_get()
 for t in [1]+times:
  s.frame_set(t);q=[]
  for i,o in enumerate(objs):
   e=o.evaluated_get(dg);m=e.data;a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
   w=np.asarray(e.matrix_world,dtype='f');a=(a@w[:3,:3].T+w[:3,3])*1000
   if t==1 and i not in (15,16):
    z=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',z.ravel());props[f'F{i}']=z
   q.append(a[::13] if i in (15,16)else a)
  mats.append([np.asarray(B[n].matrix@B[n].bone.matrix_local.inverted())[:3,:3]for n in bones]);heads.append([np.asarray((B[n.replace('Shin','Thigh')].tail if n.startswith('Shin') else B[n].head))*1000 for n in js]);coords.append(np.vstack(q))
  if t%50==0:print('sample',t,flush=True)
 np.savez(filename,X=np.asarray(coords,'f'),J=np.asarray(heads),T=times,R=np.array(mats,'f'),bones=bones,N=np.cumsum([0]+list(map(len,q))),**props)
if __name__=='__main__':
 p=Path(__file__).resolve().parent
 a=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=str(p/(a[0]+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
 sample(s,int(a[1]),int(a[2]),p/(a[3]+'.npz'))


