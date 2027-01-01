from pathlib import Path
import bpy,sys,itertools,numpy as np
sys.dont_write_bytecode=True;sys.path.insert(0,'D:/model/V52.6/Tools')
import check as ch
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='D:/model/V52.6/Temp/tt3.blend',load_ui=False,use_scripts=False)
for sc in bpy.data.scenes:
 if sc["trial"] not in ("RP2","RP3","UP3","UP2"):continue
 m=ch.meshdata(sc);ff={}
 trees={}
 for name in ['0972','Dress','0937','0940']:
  p,f=m[name]; q=p[f].mean(1)*[1000,-1000,1000]; f=f[(abs(q[:,0])<110)&(q[:,1]>0)&(q[:,2]>1210)&(q[:,2]<1380)]
  ff[name]=(p,f);trees[name]=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

 for a,b in itertools.combinations(trees,2):
  t=trees[a].overlap(trees[b])
  if not t:continue
  pp,f=ff[a];qq,g=ff[b]
  ii,jj=np.array(t).T;u=pp[f[ii]];v=qq[g[jj]]
  q=(np.maximum(u.min(1),v.min(1))+np.minimum(u.max(1),v.max(1)))*[500,-500,500]
  print(sc['trial'],a,b,len(q),np.round(q.min(0),1),np.round(q.max(0),1),"")
