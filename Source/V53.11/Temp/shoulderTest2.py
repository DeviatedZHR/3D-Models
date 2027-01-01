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
  if not len(f):continue
  vs.append(p);ts.append(f+off);off+=len(p)
 return tree(np.vstack(vs),np.vstack(ts))
def audit(sc,oo,frames):
 activate(sc,171)
 hist=[]
 for fr in frames:
  activate(sc,fr);dg=C.evaluated_depsgraph_get()
  p,t=geom(oo['Facing'],dg);tr=tree(p,t)
  d=[]
  for n in ['0972','0937','0938','0939','0940','0943','Dress']:
   a,b=geom(oo[n],dg);q=tree(a,b)
   if n=='0972':dist=np.percentile([q.find_nearest(point)[3]for point in p],[0,50,100])
   d.append(len(hits(tr,q)))
  d.append(len(selfcheck(tr,t)))
  print(fr,d,dist.round(2),len(p),p.min(0).round(),p.max(0).round(),flush=True)
  hist.append(d)
  if fr in [171,37,160]:
   np.savez(U11/('shoulderFacing'+str(fr)+'.npz'),v=p,f=t)
 print('counts',np.array(hist).sum(0),flush=True)
 return hist
if __name__=='__main__':
 sc,oo,src=begin(p10,'X1')
 import shoulderDebug as sh
 sh.apply(sc,oo,src)
 audit(sc,oo,[0,13,25,37,85,130,140,160,171]if 'all'not in sys.argv else range(172))

