"""Non-destructive validation of the old F-curves and the new samples, in a temporary Blender process."""
import sys, json, bpy, numpy as np, hashlib
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
from tracks import *
base=folder.parents[1]/'V44'
orig_t=list(range(701,1277))+list(range(1301,1398))
def test(game):
 key='game' if game else 'master'
 src=next(base.glob('*'+('游戏运行版' if game else '制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 s.frame_set(1)
 r=s.objects['Keystone' if game else 'RIG_FEMEND']
 aux=[*bpy.data.shape_keys,s.objects['37 · 表情与视线']]
 old={(obj,n,i):f for obj in [r,*aux]for (n,i),f in curves(obj).items()}
 def read(mapping):
  return np.array([[f.evaluate(t)for t in orig_t]for f in mapping.values()],'f')
 pre=read(old)
 starts=extend(s,game)
 print('EXTENDED',game,starts,flush=True)
 current={(obj,n,i):f for obj in [r,*aux]for (n,i),f in curves(obj).items()}
 post=read({k:current[k]for k in old})
 d=np.max(abs(pre-post))
 new={k:v for k,v in current.items()if k not in old}
 if new:assert np.max(np.ptp(read(new),axis=1))==0
 assert d==0,d
 assert all(f.evaluate(t)==0. for obj in aux for f in curves(obj).values() for t in (1501,int(s.frame_end)))
 for o in s.objects:
  if o.type in ('MESH','CURVE'):o.hide_viewport=True
 names=[z['name'] for z in rig]
 if not game:
  data=np.load(P/'bind.npz')
  sel=[i for i,n in enumerate(names) if n in data['names']]
  names=[names[i] for i in sel]
  rest=data['rest'][[data['names'].tolist().index(n)for n in names]]
 else:
  sel=list(range(len(rig)));rest=np.array([np.asarray(r.data.bones[n].matrix_local)for n in names])
 report=dict(old_fcurves=len(old),additional_fcurves=len(new),old_frames=len(orig_t),peak_original_curve_error=float(d),old_samples_sha256=hashlib.sha256(post.tobytes()).hexdigest(),new_bones=len(names),new_frames=0,source=src.name,clips=[])
 for start,c in zip(starts,clips):
  W=world(get_binary(c)[:,sel],rest);arr=[]
  for t in range(c['frames']):
   s.frame_set(start+t)
   arr.append(np.array([np.array(r.matrix_world@r.pose.bones[n].matrix) for n in names]))
  X=np.array(arr)
  if not game:
   a,b,d0=np.linalg.svd(X[...,:3,:3]);X[...,:3,:3]=a@d0
  peak=float(np.max(abs(W[:,:,:3,:3]-X[:,:,:3,:3])))
  err=np.linalg.norm(W[:,:,:3,3]-X[:,:,:3,3],axis=-1)*1000
  f,i=np.unravel_index(err.argmax(),err.shape)
  stats=dict(id=c['id'],start=start,end=start+c['frames']-1,max_millimeters=float(err.max()),joint=names[i],frame=int(start+f),rotation_matrix_error=peak)
  report['clips'].append(stats);report['new_frames']+=len(X)
  print('QA',key,stats,flush=True)
 (folder/('tracks_'+key+'.json')).write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 assert all(v['max_millimeters']<.01 and v['rotation_matrix_error']<.00002 for v in report['clips'])
for k in ['game','master']:
 if '--' not in sys.argv or k in sys.argv:test(k=='game')
