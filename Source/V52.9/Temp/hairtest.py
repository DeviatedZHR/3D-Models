from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'));sys.dont_write_bytecode=True
from start529 import *
import sleeve529
sc=original()
ss={s['trial']:s for s in B.scenes}
for k in ['AR2','RR2','UR2']:
 print(k,[(v8.getid(o),o.name,[a.name for a in o.data.shape_keys.key_blocks if a!=o.data.shape_keys.key_blocks[0] and a.value>0.001]) for o in ss[k].objects if o.type=='MESH' and o.data.shape_keys and (v8.getid(o) in ['0538','0972','0937','0939','0958','Dress','0940','0943'])])
print('deps',[(o.name,[(m.name,[ (s.name,getattr(s.default_value,'name','')) for n in m.node_group.nodes for s in n.inputs if s.type=='OBJECT' and s.default_value])for m in o.modifiers if m.type=='NODES'])for o in sc.objects if any(m.type=='NODES' for m in o.modifiers)][:6])
for f,base in [(1,'RR2'),(37,'UR2')]:
 apply_pose(sc,f,True);A=read_meshes(sc);C.window.scene=ss[base];C.view_layer.update();R=read_meshes(ss[base]);print('rest',base,[(i,round(float(abs(p-R[i][0]).max()),2))for i,(p,t)in A.items()if abs(p-R[i][0]).max()>.05][:36])
C.window.scene=sc;apply_pose(sc,0);sleeve529.setup(sc)
s='0538';names=['0937','0938','0939','0954','0958','0000']
for f in [13,19,23,26,30,33,37,85,95]:
 apply_pose(sc,f);d=read_meshes(sc,names+[s]);p,i=d[s];hp=bvh(d[s]);out=[]
 for k in names:
  l=np.array(hp.overlap(bvh(d[k])))
  if len(l):
   x=p[i[l[:,0]]].reshape(-1,3);x[:,0]=abs(x[:,0]);out.append([k,len(l),np.round(x.min(0),0).astype(int).tolist(),np.round(x.max(0),0).astype(int).tolist()])
 print('F',f,out,flush=True)

