"""V40 independent tests. Mocap controls applied to a pristine copy of E at frame 1.
No main timeline keys or facial motion are used. All matrices are in world metres.
"""
from pathlib import Path
import runpy,bpy,json,numpy as np,sys,time,os
p=Path(__file__).resolve().parent; w=p.parents[1];q=w/'v385';g=w/'v396';root=w.parent
def read(path):return json.loads(path.read_text('utf8'))
def emit(n,d):(p/(n+'.json')).write_text(json.dumps(d,indent=1,ensure_ascii=False,default=float),'utf8')
def module(folder,file):return runpy.run_path(str(folder/(file+'.py')))
def setup():
 global s,r,ns,L
 bpy.ops.wm.open_mainfile(filepath=str(next(root.glob('*V39.6*blend'))),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda sc:sc.name);bpy.context.window.scene=s;s.frame_set(1)
 r=s.objects['RIG_FEMEND'];L=bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value
 log=[]
 for o in s.objects:
  if o.type=='MESH'and o.data.shape_keys:
   K=o.data.shape_keys;a=K.animation_data
   if not(a and a.action):continue
   channels=[f.data_path for l in a.action.layers for st in l.strips for ch in st.channelbags for f in ch.fcurves]
   a.action=None
   cnt=0
   for k in list(K.key_blocks)[1:][::-1]:
    if k.path_from_id('value')in channels:o.shape_key_remove(k);cnt+=1
   log.append([o.name,cnt])
  if o.name.startswith('37 · 表情与视线'):
   o.animation_data.action=None
 for side in 'LR':r.pose.bones['Properties_Character_Human']['ShoulderSticky.'+side]=1.
 emit('reset',log)
 txt=(q/'compose.py').read_text('utf8')
 exec(txt[txt.index('def create('):txt.index('def save(')],globals())
def load_motion(fpath,label):
 global ns
 setup();info=read(fpath.with_suffix('.json'))
 A=np.load(fpath);ns=list(A['names']);P,Q=[A['B'+n].copy()for n in ('pos','quat')]
 for i,n in enumerate(ns):
  if n.startswith('IK-Foot.'):
   P[:,i]=A['Cpos'][:,i];Q[:,i]=A['Cquat'][:,i]
 X0,Y0=[np.array([getattr(r.pose.bones[n],k)[:]for n in ns])for k in ('location','rotation_quaternion')]
 a=create('40 / '+label,np.vstack((X0[None],P)),np.vstack((Y0[None],Q)),700,info)
 for l in a.layers:
  for strip in l.strips:
   for h in strip.channelbags:
    for c in h.fcurves:c.keyframe_points[0].co.x=1;c.update()
 activate(r,a);r.update_tag()
 s.frame_start=701;s.frame_end=700+len(P);s.frame_set(701);bpy.context.view_layer.update()
 print('LIVE',label,info['bvh'],len(P),flush=True)
 return 701,700+len(P)
def geo(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());x=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',x.ravel())
 m=np.array(e.matrix_world);return (x@m[:3,:3].T+m[:3,3])*1000
def shoes(s,a,b):
 O=[next(o for o in s.objects if o.name.startswith('31 · 皮鞋.'+i+' · 鞋底'))for i in 'LR'];t=[]
 for f in range(a,b+1):
  s.frame_set(f);t.append([geo(o)for o in O])
 return np.array(t)
def sole_stats(x):
 u=[]
 for side in (0,1):
  P=x[:,side];lo=P[:,:,2].min(1);vel=[]
  for q,r in zip(P[:-1],P[1:]):
   keep=(abs(q[:,2])<3)&(abs(r[:,2])<3)
   if keep.sum()>=3 and np.linalg.norm(np.ptp(q[keep,:2],axis=0))>90:vel.append(np.median(np.linalg.norm((q-r)[keep,:2],axis=1)))
  u.append(dict(low_mm=lo.round(6).tolist(),min_mm=float(lo.min()),negative_0p1=int(np.sum(lo<-.1)),planted=len(vel),mean_xy_mm=float(np.mean(vel))if vel else None,peak_xy_mm=float(max(vel))if vel else None))
 return u
def repair(s,a,b,tag):
 R=s.objects['RIG_FEMEND'];ac=R.animation_data.action
 result={};start=s.frame_current;X=shoes(s,a,b)
 result['before']=sole_stats(X);g=np.zeros((len(X),2))
 # Project only along world Z. 1st pass smooth precontact raised support, final pass sub-mm lower bound.
 for it in range(3):
  low=X[:,:,:,2].min(2);z=np.maximum(0.,.09-low)
  if not it:
   for k in range(1,4):
    tail=np.exp(-.5*(k/1.2)**2);z[k:]=np.maximum(z[k:],np.maximum(0.,.09-low[:-k])*tail)
    z[:-k]=np.maximum(z[:-k],np.maximum(0.,.09-low[k:])*tail)
  if z.max()<.04:break
  g+=z
  s.frame_set(a)
  for i,side in enumerate('LR'):
   bone=R.pose.bones['IK-Foot.'+side]
   W=(R.matrix_world@bone.matrix@bone.matrix_basis.inverted()).to_3x3()
   delta=np.asarray(W.inverted())[:,2][None,:]*z[:,i,None]*.001
   for l in ac.layers:
    for strip in l.strips:
     for h in strip.channelbags:
      for fc in h.fcurves:
       if fc.data_path!=bone.path_from_id('location'):continue
       for kp in fc.keyframe_points:
        ti=int(round(kp.co.x))-a
        if 0<=ti<len(X):kp.co.y+=float(delta[ti,fc.array_index])
       fc.update()
  R.update_tag();X=shoes(s,a,b)
 result['after']=sole_stats(X);result['lift_mm']=g.round(6).tolist();emit(tag+'_shoes',result)
 print('SHOES',tag,[min(x['low_mm'])for x in result['before']],[min(x['low_mm'])for x in result['after']],flush=True)
 s.frame_set(start)
def dump(s,a,b,tag):
 r=s.objects['RIG_FEMEND'];mat=[]
 for f in range(a,b+1):
  s.frame_set(f);mat.append(np.array([r.matrix_world@o.matrix for o in r.pose.bones],'f'))
 X=np.array(mat);assert np.all(np.isfinite(X));np.savez_compressed(p/(tag+'.npz'),mat=X,names=np.array([o.name for o in r.pose.bones]),times=np.arange(a,b+1),fps=24)
 print('MATRICES',tag,X.shape,flush=True)
def audit(s,a,b,tag):
 fn=module(g/'held','measure')['audit'];env=fn.__globals__
 env['clips'][tag]=a,b;env['zero']=time.monotonic();env['emit']=emit;env['source']=lambda n:next(root.glob('*V39.6*blend'))
 return fn(s,tag,'contact')
def basic():
 global s
 a,b=load_motion(p/'shuffle40.npz','HOLD independent')
 repair(s,a,b,'hold')
 log=module(g/'palm','final')['apply'](s,a,b);log['rescue']=module(g/'palm','rescue')['apply'](s,a,b)
 emit('hold_contact',log);dump(s,a,b,'hold');audit(s,a,b,'hold')
 bpy.context.preferences.filepaths.save_version=0;s.frame_set(701)
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'held.blend'),compress=True,relative_remap=False)
def left():
 global s
 h=module(g/'held','measure');s=h['open_scene']('turnleft');a,b=h['clips']['turnleft']
 repair(s,a,b,'left');dump(s,a,b,'left')
if __name__=='__main__':
 for arg in sys.argv[sys.argv.index('--')+1:]:
  if arg=='hold':basic()
  if arg=='left':left()
