from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53.2/Tools')];sys.dont_write_bytecode=True
from core531 import *
from sleeve12 import points,spin,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
a=ob['0940'].data.shape_keys

import hits531 as hits
import stretch531 as st
import skin532
d=dict(np.load(root/'Temp/Q1.npz'));edges,lab,first=st.groups(d,True)
ix=first['0972'];ed=edges['skinShoulder']-ix
tris=st.groups(d)[0]['skinShoulder']-ix
part=np.flatnonzero(lab=='0972')
v=np.load(root/'Temp/filmQ1.npy',mmap_mode='r')
ts=np.load(root/'Temp/trisQ1.npy',mmap_mode='r')
hits.parts={k:a for k,a in hits.parts.items() if '0972' in a}
def l(v,e):return st.length(v[e[:,1]]-v[e[:,0]])
def sample(ff):
    old=d['v'][1,part].astype('d')
    for i in ff:
        frame(sc,i);new=points(mesh(o));diff=st.length(new-v[i,part]);dmax=diff.max()
        if dmax<.001:continue
        x=v[i].copy();x[part]=new
        prop=l(new,ed)/l(old,ed);pd=l(new,tris)/l(old,tris)
        o1=o.evaluated_get(C.evaluated_depsgraph_get()).data
        t=ts[i].copy();mask=lab[t[:,0]]=='0972'
        faces=np.empty((len(o1.loop_triangles),3),'i');o1.loop_triangles.foreach_get('vertices',faces.ravel())
        t[mask]=faces+ix
        cols=hits.sample(x,hits.faces(d,t))
        print(i,'moving',round(dmax,3),'over°',np.sum(prop>2),'peak',round(prop.max(),4),ed[np.argmax(prop)],'p95',round(np.percentile(prop,95),4),'diag',np.sum(pd>2),round(pd.max(),3),'collisions',{k:a for k,a in cols.items()if a},flush=True)
frame(sc,171);nat=points(mesh(o));print(skin532.apply(sc,ob),flush=True);frame(sc,171);print('F171 change:',st.length(nat-points(mesh(o))).max(),flush=True)
sample(range(171))


