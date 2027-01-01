from pathlib import Path
import numpy as np,sys,bpy,json
R=Path(__file__).resolve().parents[2];T=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'Tools'));from base541 import *
s,o=load541('B1',out)
res={}
for j in [171,37,0,130,*[i for i in range(172) if i not in [171,37,0,130]]]:
 s.frame_set(j);dg=C.evaluated_depsgraph_get()
 for k in ['0938','0939','0941','0942']:
  ob=o[k].evaluated_get(dg);m=ob.data;m.calc_loop_triangles()
  f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',f.ravel())
  li=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',li)
  x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel())
  p=(x.astype('d')@np.asarray(ob.matrix_world)[:3,:3].T*1000)[li]
  if j==171:
   res[k+'f']=np.empty((172,*f.shape),'i')
   res[k+'p']=np.empty((172,*p.shape),'f')
  res[k+'f'][j]=f;res[k+'p'][j]=p
 if j==130:np.savez(T/'sample.npz',**{n:a[[171,37,0,130]]for n,a in res.items()})
 if j%30==0:print(j,flush=True)
np.savez(T/'motion.npz',**res)

