import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.12/Tools')]
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc)
import sleeve12 as sl

import sleeve13 as s
s.apply(sc,ob);o=ob['0938']
rest=sl.points(sl.mesh(o));l,x,y,R=s.chart(rest,1)
ix=np.where((abs(l-207)<48)&(y<-30)&(abs(x)<20))[0]
for f in range(114,131):
 activate(sc,f)
 h,e,w=[np.array(ar.pose.bones['DEF-'+b+'.L'].head)*1000 for b in ('UpperArm_1','Forearm_1','Wrist')]
 u=sl.normalize(h-e);v=sl.normalize(w-e)
 ref=np.stack([sl.normalize(v-u),sl.normalize(v+u),sl.normalize(np.cross(u,v))])
 ang=np.arccos(np.clip(u@v,-1,1))*180/np.pi
 p=sl.points(sl.mesh(o));a,b,c=((p-e)@ref.T).T
 print('pose',f,'angle',round(ang,1),'key',round(o.data.shape_keys.key_blocks[-1].value,3),'elbow',np.round(e),'span',np.round([a[ix].min(),a[ix].max(),b[ix].min(),b[ix].max()]))
 print('raw',round(w[2]-e[2],1),round(h[2]-e[2],1))
 if False:
  print(np.stack([ix,l[ix],x[ix],y[ix],a[ix],b[ix],c[ix]],axis=1)[np.argsort(l[ix])].round(1))
