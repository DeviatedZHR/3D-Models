"""Every frame evaluated by Blender with geometry15.py's bone and vertex conventions."""
import sys,os
sys.dont_write_bytecode=True;os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from core531 import *
def export(sc):
 k=sc['trial'];b=rigof(sc).pose.bones
 units=ids(sc);ids1=sorted(units)
 p=np.load(U/(k+'.npz'))
 assert p['ids'].tolist()==ids1
 frame_ref=dict(zip(p['frames'],p['v']))
 nv=len(p['part']);sizes=np.bincount(p['part'])
 r=[];h=[];t=[];mxe={}
 v=np.lib.format.open_memmap(U/f'film{k}.npy',mode='w+',shape=(171,nv,3),dtype=np.float32)
 # Retain the active triangulation, which can switch diagonals as a quad bends.
 fs=np.lib.format.open_memmap(U/f'tris{k}.npy',mode='w+',shape=(171,len(p['f']),3),dtype=np.int32)
 for f in range(171):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  if k=='Q0':
   r.append([np.array((a.matrix@a.bone.matrix_local.inverted()).to_3x3(),'d')for a in b])
   h.append([np.array(a.head,'d')*1000 for a in b])
   t.append([np.array(a.tail,'d')*1000 for a in b])
  i=0;ii=0
  for size,n in zip(sizes,ids1):
   o=units[n].evaluated_get(dg);m=o.data
   mat=np.asarray(o.matrix_world)
   pos=morph10.coords(m.vertices)@mat[:3,:3].T+mat[:3,3]*1000
   assert len(pos)==size
   m.calc_loop_triangles();nt=len(m.loop_triangles);idx=fs[f,ii:ii+nt];m.loop_triangles.foreach_get('vertices',idx.ravel());idx+=i;ii+=nt
   v[f,i:i+size]=pos;i+=size
  assert ii==len(p['f']) and i==nv and np.isfinite(v[f]).all()
  if f in frame_ref:
   err=float(np.abs(frame_ref[f]-v[f]).max())
   assert err<.001,(k,f,err)
   mxe[str(f)]=err
  if f%50==0:print('film export',k,f,flush=True)
 v.flush();fs.flush()
 if k=='Q0':
  np.savez(U/'filmSeq.npz',bn=[a.name for a in b],h=h,t=t,r=r,f=np.arange(171))
 (U/f'film{k}.source.json').write_text(json.dumps(dict(blend=args[0],trial=k,vertices=nv,checked_mm=mxe)),encoding='utf8')
 print('complete',k,mxe,flush=True)
rr.load(D/args[0])
for k in args[1:] or keys:export(next(s for s in B.scenes if s['trial']==k))
