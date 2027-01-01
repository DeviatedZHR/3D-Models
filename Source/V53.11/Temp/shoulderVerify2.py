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

def query(sc,oo):
 activate(sc,171);dg=C.evaluated_depsgraph_get()
 d=np.load(U11/'shoulderQuery.npz')
 p,n,dist=d['p'],d['n'],d['d']
 cn=tree(*geom(oo['0937'],dg))
 dV=np.array([cn.ray_cast(q,[0.,0.,1.])[3]for q in p])
 s=np.ones(len(p),bool)
 for key in ['0938','0939','0940','0943','0974']:
  tr=tree(*geom(oo[key],dg))
  z=np.array([tr.ray_cast(p1,n1,float(di)-.001)[3]is None for p1,n1,di in zip(p,n,dist)])
  zv=np.array([tr.ray_cast(p1,[0.,0.,1.],float(di)-.001)[3]is None for p1,di in zip(p,dV)])
  s&=z&zv
  print(key,s.sum(),np.median(dist[s]),flush=True)
  if key=='0943':selected=s.copy()
 return d,selected
def report(sc,oo,frames):
 d,selected=query(sc,oo);t=d['tri'][selected];bary=d['bary'][selected]
 out=dict(poses={},angles=RAYS,points=int(len(t)),baseline=['0938','0939','0940','0943'],original_gap=np.percentile(d['d'][selected],[0,50,100]).round(3).tolist())
 for f in frames:
  activate(sc,int(f));dg=C.evaluated_depsgraph_get()
  v,ff=geom(oo['0972'],dg);co=others(oo,dg,['Facing']);face=tree(*geom(oo['Facing'],dg))
  pts=np.einsum('ijk,ij->ik',v[t],bary)
  a,b,c=v[t].transpose(1,0,2);normals=k.unit(np.cross(b-a,c-a))
  q=pts+normals*.03
  dist=np.array([face.find_nearest(pt)[3]for pt in pts])
  axis=np.array([face.ray_cast(pt,nm)[3]or 0 for pt,nm in zip(q,normals)])
  print('misses',d['p'][selected][axis<=0],flush=True)
  record=[]
  for az,e in RAYS:
   ang=direction(az,e)
   ids=np.flatnonzero(normals@np.array(ang)>1e-6)
   base=[i for i in ids if co.ray_cast(q[i],ang)[3]is None]
   remain=[i for i in base if face.ray_cast(q[i],ang)[3]is None]
   if remain:print('rem',az,e,d['p'][selected][remain].round(1).tolist()[:5],flush=True)
   record.append([len(base),len(remain)])
  r=np.array(record)
  print('F',f,'normal misses',sum(axis<=0),'total',r.sum(0),'max',r.max(0),'front',[record[RAYS.index([-15,e])] for e in [0,25,40]],'gap',np.percentile(dist,[0,50,100]).round(2),flush=True)
  out['poses'][str(f)]=dict(rows=record,total=r.sum(0).tolist(),max=r.max(0).tolist(),gap=np.percentile(dist,[0,50,100]).round(3).tolist(),miss=int(sum(axis<=0)))
 (U11/'shoulderVisTest.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
if __name__=='__main__':
 sc,oo,src=begin(p10,'X1')
 import shoulderDebug as sh
 sh.apply(sc,oo,src)
 report(sc,oo,[171,160,37,130,0,13,25,35,85,140,150,163])

