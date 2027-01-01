from pathlib import Path
import bpy,numpy as np
def capture(s,start,end):
 r=s.objects['RIG_FEMEND'];B=r.pose.bones
 def sel(k):return next(o for o in s.objects if o.name.startswith(k))
 O=[sel('手掌与前臂.'+h)for h in 'LR']+[sel('双腿 ·'),sel('35 · 安全')]+[sel('31 · '+n)for n in ['挂颈内裙','侧裙','钴蓝']]
 dg=bpy.context.evaluated_depsgraph_get()
 def tri(o):
  tc=o.evaluated_get(dg).data.loop_triangles;a=np.empty((len(tc),3),'i');tc.foreach_get('vertices',a.ravel());return a
 s.frame_set(start)
 topo=np.vstack([tri(o)+sum(len(y.evaluated_get(dg).data.vertices)for y in O[2:i])for i,o in enumerate(O[2:],2)])
 def get(o,skip=1):
  e=o.evaluated_get(dg);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());W=np.array(e.matrix_world,dtype='f');return (a[::skip]@W[:3,:3].T+W[:3,3])*1000
 d={'topo':topo,'nt':np.array([len(tri(o))for o in O[2:]]),'nv':np.array([len(o.evaluated_get(dg).data.vertices)for o in O[2:]])}
 ks=['Wrist.L','Wrist.R','Thigh.L','Thigh.R','Forearm.L','Forearm.R']
 samples=[];hands=[];m=[];fps=[]
 for f in range(start,end+1):
  s.frame_set(f);hands.append(np.array([get(o,21)for o in O[:2]]));samples.append(np.vstack([get(o)for o in O[2:]]));m.append(np.array([np.array(B[k].matrix)for k in ks]));fps.append(np.array([[[np.array(B['Finger_'+a+str(k)+'.'+h].matrix)for k in [1,2,3]]for a in ('Index','Middle','Ring','Pinky','Thumb')]for h in 'LR']))
  if not (f-start)%100:print('sample',f,flush=True)
 d.update(x=np.array(samples),h=np.array(hands),m=np.array(m),fps=np.array(fps))
 return d
if __name__=='__main__':
 p=Path(__file__).resolve().parent
 bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v395/approved.blend'),load_ui=False,use_scripts=False);s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 np.savez(p/'src.npz',**capture(s,701,1276))
