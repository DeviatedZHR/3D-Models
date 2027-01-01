from pathlib import Path
import sys
R11=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(R11/'Tools'),str(R11.parent/'V53.10/Tools')]
from base5310 import *
U11=R11/'Temp';A11=R11/'Audit'
import math
RAYS=[[a,e]for e in (0,25,40,60,-20)for a in range(-180,180,15)]
def direction(a,e):
 a,e=math.radians(a),math.radians(e);return [math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]
def observations(sc,oo):
 activate(sc,171);dg=C.evaluated_depsgraph_get()
 v,f=geom(oo['0972'],dg);b=tree(v,f)
 tv,tf=geom(oo['0937'],dg);co=tree(tv,tf)
 shell=others(oo,dg,['0937','0972','Facing'])
 ixs=[];pts=[];dist=[];nr=[];zero=[];vfirst=[];sfirst=[];g=[]
 for side in [-1,1]:
  for x in range(80,156):
   for y in range(-75,76):
    p,n,i,_=b.ray_cast([side*x,y,1600.],[0.,0.,-1.])
    if p is None or p.z<=1315:continue
    if n.z<0:n=-n
    a=co.ray_cast(p,[0.,0.,1.])[3]
    d=co.ray_cast(p,n)[3]
    if a is None or d is None:continue
    p=np.array(p);n=np.array(n)
    t=shell.ray_cast(p,[0.,0.,1.])[3];u=shell.ray_cast(p,n)[3]
    pts.append(p);ixs.append(i);dist.append(d);nr.append(n)
    vfirst.append(t is None or t>a-.001);sfirst.append(u is None or u>d-.001)
 pp,ii,dd,nn,vf,sf=map(np.asarray,(pts,ixs,dist,nr,vfirst,sfirst))
 for mask in [vf|True,vf,sf,vf&sf]:
  print('pool',len(dd[mask]),'dist',np.percentile(dd[mask],[0,50,100]),flush=True)
 sel=vf&sf
 tri=v[f[ii]];a,b,c=tri.transpose(1,0,2)
 m=np.stack([a-c,b-c,nn],axis=2)
 bary=(np.linalg.inv(m)@(pp-c)[:,:,None])[:,:2,0];bary=np.c_[bary,1.-bary.sum(1)]
 np.savez(U11/'shoulderQuery.npz',p=pp,tri=f[ii],d=dd,n=nn,sel=sel,bary=bary)
 return pp[sel],f[ii[sel]],bary[sel],dd[sel]
def others(oo,dg,skip,include=None):
 vs=[];ts=[];off=0
 for n,o in oo.items():
  if n in skip or (include is not None and n not in include):continue
  if o.type!='MESH' or o.hide_render:continue
  p,f=geom(o,dg)
  if not len(f)or p[:,2].max()<1100:continue
  vs.append(p);ts.append(f+off);off+=len(p)
 return tree(np.vstack(vs),np.vstack(ts))
sc,oo,src=begin(p10,'X1');activate(sc,171);dg=C.evaluated_depsgraph_get()
d=np.load(U11/"shoulderQuery.npz");p=d['p'];n=d['n'];dist=d['d'];cn=tree(*geom(oo['0937'],dg));dV=np.array([cn.ray_cast(q,[0.,0.,1.])[3]for q in p])
s=np.ones(len(p),bool);sv=s.copy()
for key,o in oo.items():
 if o.hide_render or key in ['0937','0972']:continue
 v,f=geom(o,dg)
 if not len(f)or v[:,2].max()<1300:continue
 b=tree(v,f)
 z=np.array([b.ray_cast(p1,n1,float(di)-.001)[3]is None for p1,n1,di in zip(p,n,dist)])
 zv=np.array([b.ray_cast(p1,[0.,0.,1.],float(di)-.001)[3]is None for p1,di in zip(p,dV)])
 if not z.all()or not zv.all():print(key,(~z).sum(),(~zv).sum(),(z&zv&s&sv).sum())
 s&=z;sv&=zv
print('all',s.sum(),sv.sum(),(s&sv).sum(),[(mask.sum(),np.median(dist[mask]))for mask in [(dist<th)&s&sv for th in [15,18,20,24,30,60]]])

