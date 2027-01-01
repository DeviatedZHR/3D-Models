"""Every frame evaluated by Blender with geometry13.py's bone and vertex conventions."""
import sys,os
sys.dont_write_bytecode=True;os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from core13 import *
def export(sc):
 k=sc['trial'];b=rigof(sc).pose.bones
 units=ids(sc);ids1=sorted(units)
 p=np.load(U/(k+'.npz'))
 assert p['ids'].tolist()==ids1
 frame_ref=dict(zip(p['frames'],p['v']))
 nv=len(p['part']);sizes=np.bincount(p['part'])
 r=[];h=[];t=[];mxe={}
 v=np.lib.format.open_memmap(U/f'film{k}.npy',mode='r',shape=(171,nv,3),dtype=np.float32)
 for f in range(171):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  if k=='A0':
   r.append([np.array((a.matrix@a.bone.matrix_local.inverted()).to_3x3(),'d')for a in b])
   h.append([np.array(a.head,'d')*1000 for a in b])
   t.append([np.array(a.tail,'d')*1000 for a in b])
  i=0
  for size,n in zip(sizes,ids1):
   o=units[n].evaluated_get(dg);m=o.data
   mat=np.asarray(o.matrix_world)
   pos=morph10.coords(m.vertices)@mat[:3,:3].T+mat[:3,3]*1000
   assert len(pos)==size
   assert np.array_equal(v[f,i:i+size],pos.astype('f')),(k,f,n);i+=size
  assert i==nv and np.isfinite(v[f]).all()
  if f in frame_ref:
   err=float(np.abs(frame_ref[f]-v[f]).max())
   assert err<.001,(k,f,err)
   mxe[str(f)]=err
  if f%50==0:print('film export',k,f,flush=True)
 v.flush()
 if k=='A0':
  seq=np.load(U/'filmSeq.npz')
  for a,u in zip(['h','t','r'],[h,t,r]):assert np.array_equal(seq[a],np.array(u)),a
 (U/f'film{k}.source.json').write_text(json.dumps(dict(blend=args[0],trial=k,vertices=nv,checked_mm=mxe,matched_all_frames=True)),encoding='utf8')
 print('complete',k,mxe,flush=True)
rr.load(D/args[0])
for k in args[1:]:export(next(s for s in B.scenes if s['trial']==k))
