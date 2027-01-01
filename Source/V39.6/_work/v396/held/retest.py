"""Post-freeze wrist anchoring. Rerun contact caches from exactly the same posed samples.
Reopen the test rig, apply the frozen arm and hand algorithms unchanged, install the new cuff response,
verify skeleton invariance and count only groups that can be affected by the cuff setting.
No independently selected frame receives a correction, including the new HOLD segment."""
from pathlib import Path
import sys,os,runpy,time,math,json,hashlib,subprocess
import bpy,numpy as np
from mathutils import Vector,Euler
p=Path(__file__).resolve().parent
exec((p/'measure.py').read_text('utf8').split("if __name__=='__main__':")[0],globals())
args=sys.argv[sys.argv.index('--')+1:];host=args.pop(0);zero=time.monotonic()
cur=p/'frozen396';os.environ.update(NUMBA_CACHE_DIR=str(p/'nbcache'),PYTHONDONTWRITEBYTECODE='1')
def module(n):return runpy.run_path(str(cur/(n+'.py')))
def maxlen(x):return float(np.linalg.norm(x,axis=-1).max())
def displacement(cache,k):
 a=cache[f'coef{k}'];b=cache[f'mode{k}'];T=len(a)
 return (a@b.reshape(b.shape[0],b.shape[1]*3)).reshape(T,-1,3)*1000.
def alternate(n):
 a,b=clips[n]
 d=fetch('D_'+n);initial=fetch('E_'+n);mh=fetch('method_'+n)
 assert d['source_hash']==initial['source_hash']==mh['source']==sha(source(n))
 for k,h in mh['code'].items():assert sha(cur/k)==h,k
 x=p/(n+'_x.npz');y=p/(n+'_y.npz');z=p/(n+'_z.npz')
 print('ANCHOR',n,time.monotonic()-zero,flush=True)
 subprocess.run([host,str(cur/'final_cuff.py'),str(x),str(z)],check=True,env=dict({k:v for k,v in os.environ.items() if k not in ('PYTHONHOME','PYTHONPATH')},OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2'))
 pre=np.load(y);post=np.load(z)
 assert np.array_equal(pre['names'],post['names'])and np.array_equal(pre['T'],post['T'])
 widths={}
 for k in range(15):
  widths[str(pre['names'][k])]=maxlen(displacement(post,k)-displacement(pre,k))
  if k not in (0,1,12,13):assert widths[str(pre['names'][k])]<.0005,(k,widths[str(pre['names'][k])])
 print('unchanged except cuff and hardware',widths,flush=True)
 s=open_scene(n)
 support=runpy.run_path(str(p/'support.py'))['sample']
 support(s,n,a,b,'D')
 for label in ('shoulder','palm'):
  s.frame_set(a);bpy.context.view_layer.update()
  module(label+'/final')['apply'](s,a,b)
 module('apply')['install'](s,z)
 support(s,n,a,b,'R')
 s.frame_set(a);bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get();r=s.objects['RIG_FEMEND'];pb=r.pose.bones
 obj={int(k):s.objects[v]for k,v in initial['groups'].items()}
 use=[2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,22,24,26,27]
 F={}
 for k in use:
  fs=obj[k].evaluated_get(dg).data.loop_triangles;ids=np.empty((len(fs),3),'i')
  fs.foreach_get('vertices',ids.ravel());F[k]=ids.tolist()
 def geo(k):
  e=obj[k].evaluated_get(dg);W=np.array(e.matrix_world);x=np.empty((len(e.data.vertices),3),'f')
  e.data.vertices.foreach_get('co',x.ravel());return 1000*(x@W[:3,:3].T+W[:3,3])
 def tree(k):
  if k not in trees:trees[k]=BVHTree.FromPolygons(X[k].tolist(),F[k],all_triangles=True)
  return trees[k]
 def count(i,j):
  if (bb[i][1]<bb[j][0]).any()or(bb[i][0]>bb[j][1]).any():return 0
  return len(tree(i).overlap(tree(j)))
 def group(left,right):
  return sum(count(i,j)for i in left for j in right)
 globalPeak=0.;out=[];residual=[]
 for step in initial['rows']:
  f=step['frame'];s.frame_set(f)
  joints=np.array([r.matrix_world@pb[j].head for j in initial['joints']])*1000.
  error=maxlen(joints-np.array(step['joints']));globalPeak=max(globalPeak,error)
  if error>.01:raise RuntimeError(('pose changed',n,f,error))
  X={k:geo(k)for k in use};bb={k:(x.min(0),x.max(0))for k,x in X.items()};trees={}
  pair={}
  for label,left in [('cuff',[4,5]),('hardware',[16,17])]:
   for cat,right in [('panel',[8,9,10]),('silk',[11,12,13]),('body',[2,3,26,27]),('face',[24]),('ornaments',[14,15]),('collar',[22])]:
    pair[label+'_'+cat]=group(left,right)
   pair[label+'_hair']=0
  # Only evaluate hair if an actual bounding box overlaps a cuff or ring.
  hair=obj[23].evaluated_get(dg);M=np.array(hair.matrix_world)
  box=(np.array(hair.bound_box)@M[:3,:3].T+M[:3,3])*1000
  lo=box.min(0);hi=box.max(0);H=None;inv=np.array(hair.matrix_world.inverted())
  for k in (4,5,16,17):
   if (bb[k][1]<lo).any()or (bb[k][0]>hi).any():continue
   if H is None:H=BVHTree.FromObject(obj[23],dg)
   tr=BVHTree.FromPolygons((X[k]@inv[:3,:3].T*.001+inv[:3,3]).tolist(),F[k],all_triangles=True)
   pair[('cuff'if k<6 else 'hardware')+'_hair']+=len(H.overlap(tr))
  # Validate only the pre-declared body residuals again and estimate open-surface normal depth.
  if step['cuts'].get('body',0):
   total=0
   for h in (0,1):
    X[h]=geo(h)
    if h not in F:
     faces=obj[h].evaluated_get(dg).data.loop_triangles;ids=np.empty((len(faces),3),'i')
     faces.foreach_get('vertices',ids.ravel());F[h]=ids.tolist()
    for j in (2,3):
     pairs=tree(h).overlap(tree(j))
     if not pairs:continue
     total+=len(pairs)
     ids=np.asarray(F[h],dtype=np.int32);seed=np.unique(ids[np.asarray(pairs)[:,0]])
     mask=np.zeros(len(X[h]),bool);mask[seed]=1
     for z0 in range(5):mask[ids[mask[ids].any(1)].ravel()]=1
     values=[]
     for q in X[h][mask]:
      v,normal,face,dist=tree(j).find_nearest(q)
      values.append(float(np.dot(np.array(v)-q,np.array(normal))))
     residual.append(dict(frame=f,hand='LR'[h],target='legs'if j==2 else'under',hits=len(pairs),local_normal_peak_mm=round(max(0.,max(values)),5)))
   assert total==step['cuts']['body'],(n,f,total,step['cuts']['body'])
  pair['left_right_cuffs']=count(4,5)
  out.append(dict(frame=f,pose_error_mm=round(error,7),pairs=pair))
  if f%50==0:print('R',n,f,round(globalPeak,7),round(time.monotonic()-zero,1),flush=True)
 tab={}
 for key in out[0]['pairs']:
  vals=np.array([row['pairs'][key]for row in out])
  tab[key]=dict(frames=int(np.count_nonzero(vals)),pairs=int(vals.sum()),peak=int(vals.max()),at=out[int(vals.argmax())]['frame'] if vals.max()else None)
 report=dict(name=n,source=sha(source(n)),frames=b-a+1,same_cache_sha=sha(x),initial_sha=sha(y),final_sha=sha(z),code=sha(cur/'final_cuff.py'),material_delta_mm=widths,peak_joint_error_mm=globalPeak,retest=tab,body_residual_recheck=residual,rows=out)
 emit('retest_'+n,report)
 print('RETESTED',n,tab['cuff_panel'],tab['hardware_panel'],globalPeak,round(time.monotonic()-zero,1),flush=True)
if not (p/'summary.json').is_file():raise RuntimeError('Initial pass must be complete')
for n in args or clips:alternate(n)

