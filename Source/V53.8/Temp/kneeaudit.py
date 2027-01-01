import sys, numpy as np,bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True;sys.path[:0]=[str(R/'Tools'),str(R.parent/'V53.7'/'Tools')]
from case537 import *
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V53.7/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2');activate(sc,0);oo=ids(sc)
src=next((a for a in sc.objects if a.type=='ARMATURE' and len(a.data.bones)>700),None)
skin=oo['0972'];arm=next(m.object for m in skin.modifiers if m.type=='ARMATURE')
import knee538
print("APPLY",knee538.apply(sc,oo,src))
copy=skin.copy();sc.collection.objects.link(copy)
for m in list(copy.modifiers):
 if m.type=='MASK':copy.modifiers.remove(m)
w=np.load(R.parent/'V53.7/Temp/K2.npy',mmap_mode='r')[:,94683:106686]
b=np.load(R.parent/'V53.7/Temp/K2_bones.npz')

import json
import kit535 as kit
Q=np.array(w[0],'d')
E=kit.edges(kit.T)
mask=((Q[E,2]>505)&(Q[E,2]<640)).all(axis=1)
E=E[mask];dist=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1);E=E[dist>1];dist=dist[dist>1]
def measurement(q,joints):
 r=np.linalg.norm(q[E[:,0]]-q[E[:,1]],axis=1)/dist
 return dict(left_mm=float(np.linalg.norm(q[2314]-joints[0])),right_mm=float(np.linalg.norm(q[9191]-joints[1])),edge_p99=float(np.percentile(r,99)),edge_max=float(r.max()),edge_min=float(r.min()))
def drive():
 test=[]
 for f in range(172):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  q=coords(copy,dg)
  d=np.linalg.norm(q-w[f],axis=1)
  hd=b['heads'][f,[b['names'].tolist().index('DEF-Knee_1.'+s)for s in ('L','R')]]
  sj=np.array([src.matrix_world@src.pose.bones[j+'ひざD'].head for j in '左右'])*1000
  obj=parts(oo,dg,['0972','0959','0960','Dress','0940'])
  tri={n:tree(*u)for n,u in obj.items()}
  hit={n:int(len(hits(tri[n],tri['0972'])))for n in tri if n!='0972'}
  hit['self']=int(len(selfcheck(tri['0972'],obj['0972'][1])))
  test.append(dict(frame=f,delta_max_mm=float(d.max()),joint_diff_mm=float(np.linalg.norm(sj-hd,axis=1).max()),K2=measurement(w[f],hd),new=measurement(q,hd),hits=hit))
  if f%20==0:print(f,'checked',flush=True)
 return test
d=np.load(R.parent/'V53.3/Temp/refsX.npz')
sel=((d['part']==9)|(d['part']==10))
ids=np.where(sel)[0];qu=np.argmin(np.linalg.norm(d['v'][0,ids,None]-Q[[2314,9191]],axis=-1),axis=0)
idx=ids[qu]
ref={int(f):np.linalg.norm(d['v'][j,idx]-d['joints'][j,[20,11]],axis=1).tolist() for j,f in enumerate(d['frames'])}
report={'scope':'Knee-only intervention in the V53.7 K2 original test sequence, before independent cloth updates. Coordinates mm. Original vertex IDs. Edges in 505 < z0 < 640 at both ends, omitted rest length <=1 mm. Reference X has its own pose at F160 and is not the same exact sitting angle.','front_vertices':[2314,9191],'X_front_vertices':idx.tolist(),'X_front_mm':ref,'edge_count':len(E),'data':drive()}
(R/'Audit/knee538.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf-8')
print(report['data'][160],ref[160])
