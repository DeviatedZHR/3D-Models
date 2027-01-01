import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build535 import *
from hit535 import tree,selfcheck
sc,s1,obs=start()
print(C.scene.name,C.scene.frame_current,[(a.spaces.active.shading.type,a.spaces.active.region_3d.view_distance)for a in C.screen.areas if a.type=='VIEW_3D'])
result={}
for sc in list(B.scenes)[:1]:
 obs=ids(sc);d=result[sc['trial']]={}
 for f in [0,130]:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  for n in ['Dress','0940','0938','0939','0937']:
   o=obs[n];m=o.evaluated_get(dg).data;p=coords(o,dg)
   t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
   pair=selfcheck(tree(p,t),t)
   if len(pair):
    a=p[t[pair[:,0]]].mean(1);b=p[t[pair[:,1]]].mean(1)
   if len(pair):
    idx=np.flatnonzero(k.lab==n)
    z=k.v[idx[t[pair[:,0]]]].mean(1)
    if f==0 and n=='Dress':
     for h,b0 in pair:
      print('tri',t[h].tolist(),t[b0].tolist(),np.round(p[t[h]].mean(0),1),np.round(p[t[b0]].mean(0),1))
     np.savez(U5/'dress.npz',p=p,t=t,pair=pair,idx=idx)
    b,c=np.unique((z/60).round().astype(int)*60,axis=0,return_counts=True);print(f,n,len(pair),'zones',np.column_stack([b,c])[np.argsort(-c)[:10]].tolist())
   d.setdefault(n,{})[f]=len(pair)
 print(sc.name,{n:(a[0],a[130],max(a.values()))for n,a in d.items()})
from export535 import run
run(sc,obs)
