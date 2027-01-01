from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'));from core12 import *;rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)

from mathutils.bvhtree import BVHTree
from collections import Counter
def get(n):
 o=ob[n].evaluated_get(C.evaluated_depsgraph_get());m=o.data;m.calc_loop_triangles()
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
 return v.astype('d')*1000,t
def tree(p,f):return BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
def conflicts(p,f,q,g,a,b,self):
 j=np.array(a.overlap(b),'i').reshape(-1,2)
 if self:j=j[j[:,0]<j[:,1]]
 if not len(j):return j
 v=p[f[j[:,0]]];w=q[g[j[:,1]]];d=v[:,:,None,:]-w[:,None,:,:]
 return j[(d*d).sum(-1).min((1,2))>.002**2]
def calc(n):
 p,f=get('0937');a=tree(p,f);out=[]
 for j in names:
  if j=='0937':q,g=p,f;b=a
  else:q,g=get(j);b=tree(q,g)
  w=conflicts(p,f,q,g,a,b,j=='0937');out.append(len(w))
  if dump and len(w):data[str(n)+'_'+j]=f[w[:,0]];data['b'+str(n)+'_'+j]=g[w[:,1]]
  if j=='0972':
   dist=np.array([b.find_nearest(v*.001)[-1]*1000. for v in p]);out.append(round(float(dist.min()),2))
 q,g=get('0974');b=tree(q,g);w=conflicts(q,g,q,g,b,b,True)
 out.append(len(w))
 if dump and len(w):
  data[str(n)+'_self']=g[w[:,0]];data['b'+str(n)+'_self']=g[w[:,1]]
 if dump:data['v'+str(n)]=get('0943')[0]
 if dump:data['m'+str(n)]=q;data['c'+str(n)]=get('0940')[0]
 q,g=get('0943');b=tree(q,g);w=conflicts(q,g,q,g,b,b,True)
 out.append(len(w))
 if dump and len(w):
  data[str(n)+'_selfV']=g[w[:,0]];data['b'+str(n)+'_selfV']=g[w[:,1]]
 for j in ['0940','0938','0939','0974']:
  c,h=get(j);e=tree(c,h);w=conflicts(q,g,c,h,b,e,False)
  out.append(len(w))
  if dump and len(w):
   data[str(n)+'_vs'+j]=g[w[:,0]];data['b'+str(n)+'_vs'+j]=h[w[:,1]]
 return out
names=['0937','0972','0940','0938','0939','0958','Metal','Seat','Dress','0943','0974']
frames0=[0,1,5,10,13,20,25,29,30,31,37,85,112,118,120,124,126,130,135,140,146,149,150,155,160,165]
dump='dump'in args
if 'raw'in args:
 ob['0937'].modifiers[-1].show_viewport=False
if 'try'in args:
 sys.path.insert(0,str(Path.cwd()/'Tools'))
 if 'sleeve'in args:
  import coat13,arm13,sleeve13
  for mo in (coat13,arm13,sleeve13):mo.apply(sc,ob);activate(sc,0)
 sys.path.insert(0,str(Path.cwd()/'Temp'))
 import collar13j as collar13;print(collar13.apply(sc,ob),flush=True)
data={}
print(names,flush=True)
if 'all' in args:frames0=range(171)
if 'rapid' in args:frames0=[0,1,25,29,37,85,130,150]
for fr in frames0:
 activate(sc,fr);print(fr,*calc(fr),flush=True)
 if dump:data['p'+str(fr)]=get('0937')[0]
if dump:np.savez(Path.cwd()/'Temp'/('collar13'+args[0]+'.npz'),**data)






