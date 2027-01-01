"""Read the unmodified V52.8 AR2 and export source measurements; nothing is saved to the blend."""
import bpy,sys,json,hashlib,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent;V=T.parents[1];D=V/'Temp/ref';D.mkdir(exist_ok=True,parents=True)
sys.dont_write_bytecode=True
sys.path[:0]=[str(T.parent),str(T)]
from pm import pm
C=bpy.context
path=V.parent/'V52.8/Blender/V52.8-基石少女.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
sc=C.window.scene=next(s for s in bpy.data.scenes if s['trial']=='AR2')
sc.frame_set(1);C.view_layer.update()
arm=next(o for o in sc.objects if o.type=='ARMATURE')
bn=[b.name for b in arm.pose.bones];index={b:i for i,b in enumerate(bn)}
def code(o):
 if 'id524'in o:return o['id524']
 if 'id523'in o:return o['id523']
 return o.name.split('Game_')[-1].split('.')[0].replace('V521_','')
if 'driveronly' not in sys.argv:
 p=[];f=[];matid=[];ids=[];ws=[];start=0
 for ob in sc.objects:
  if ob.type!='MESH':continue
  n=code(ob);me=ob.data;dg=C.evaluated_depsgraph_get();e=ob.evaluated_get(dg);ev=e.data if len(e.data.vertices)==len(me.vertices) else me
  W=np.array(e.matrix_world);a=np.empty((len(ev.vertices),3),'f');ev.vertices.foreach_get('co',a.ravel())
  p.append(1000*(a@W[:3,:3].T+W[:3,3]));matid.extend([n]*len(me.vertices))
  me.calc_loop_triangles();ff=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('vertices',ff.ravel());f.append(ff+start)
  start+=len(a);table={j.index:index[j.name]for j in ob.vertex_groups if j.name in index}
  for v in me.vertices:
   row=[(table[g.group],g.weight) for g in v.groups if g.group in table and g.weight>1.e-8]
   ws.append([q[1]for q in row]);ids.append([q[0]for q in row])
 L=max(map(len,ids));W=np.array([a+[0]*(L-len(a)) for a in ws]);I=np.array([a+[0]*(L-len(a)) for a in ids])
 print('K',len(I),L,(W.sum(1)<.99).sum(),len(set(matid)))
 np.savez(D/'AR2.npz',p=np.concatenate(p),f=np.concatenate(f),n=bn,ids=I,ws=W,part=matid,loc=np.array([b.head for b in arm.pose.bones])*1000,parents=[index[b.parent.name] if b.parent else -1 for b in arm.pose.bones],sha=hashlib.sha256(path.read_bytes()).hexdigest())
 for k in 'DX':
  a=pm(k);n=a['n'];a['parents']=[b['par']for b in a.pop('bones')];a['part']=np.full(len(a['p']),-1,'i')
  for j,row in enumerate(a.pop('mats')):a['part'][a['f'][row[2]:row[3]].ravel()]=j
  assert a['title']==('EndminfUnmasked' if k=='D' else 'SweetPie')
  print(k,a['title'],len(n),a['cnt'],flush=True)
  np.savez(D/(k+'.npz'),**a)
if 'measure' in sys.argv:sys.exit(0)
import pose529
rr=[];h=[];tt=[]
for frame in range(1,110,3):
 pose529.apply_pose(sc,frame,old=False);C.view_layer.update()
 rr.append([np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3(),'d')for b in arm.pose.bones])
 h.append([np.array(b.head,'d')*1000 for b in arm.pose.bones]);tt.append([np.array(b.tail,'d')*1000 for b in arm.pose.bones])
 print(frame,np.round(h[-1][index['DEF-Wrist.R']],1),flush=True)
np.savez(D/'sequence.npz',bn=bn,r=rr,h=h,t=tt,f=np.arange(1,110,3),pose_sha=hashlib.sha256((T.parent/'pose529.py').read_bytes()).hexdigest())

