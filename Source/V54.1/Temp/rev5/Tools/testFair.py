from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from shell14 import Graph,add
from seatStars import pairs
def apply(s,o):
 b16.activate(s,171);dg=C.evaluated_depsgraph_get()
 for n,cuff,spans in pairs:
  ob=o[n];v,t=b16.geom(ob,dg);p,f=b16.geom(o[cuff],dg);tree=b16.tree(p,f)
  ids=np.zeros((len(v),3),'i');bary=np.zeros_like(v);zoom=np.zeros(len(v));w=np.zeros(len(v))
  for lo,hi in spans:
   for i in range(lo,hi):
    pt,nor,ix,d=tree.find_nearest(v[i])
    ids[i]=f[ix];tri=p[f[ix]]
    x,y=tri[1]-tri[0],tri[2]-tri[0];z=np.cross(x,y);z/=np.linalg.norm(z)
    a,b,h=np.linalg.solve(np.stack([x,y,z],axis=1),v[i]-tri[0])
    bary[i]=[1-a-b,a,b];zoom[i]=(h+(1.79 if lo in (0,471) else .0))*.001;w[i]=1.0
   print(n,lo,hi,'binding',np.round(np.percentile(zoom[lo:hi]*1000,[0,50,100]),2),np.round(np.max(abs(bary[lo:hi])),3),flush=True)
  g=Graph('V54.1 · 袖口星饰曲面跟随')
  q=g.src(o[cuff],-12,6)
  hold=[];total=None
  def field(name,a,ty,x,y):
   name='star_'+name
   add(ob.data,name,a,ty)
   return g.attr(name,x,y,ty)
  for k0 in range(3):
   y=5-3*k0
   a=g.sample(q,g.pos,field('id'+str(k0),ids[:,k0],'INT',-11,y),-9,y)
   hold.append(a)
   ac=g.vec('SCALE',a,field('b'+str(k0),bary[:,k0],'FLOAT',-9,y-1),-7,y)
   total=ac if total is None else g.vec('ADD',total,ac,-6+k0,4)
  x=g.vec('SUBTRACT',hold[1],hold[0],-6,1)
  y=g.vec('SUBTRACT',hold[2],hold[0],-6,-1)
  nor=g.vec('NORMALIZE',g.vec('CROSS_PRODUCT',x,y,-5,0),None,-4,0)
  dst=g.vec('ADD',total,g.vec('SCALE',nor,field('height',zoom,'FLOAT',-4,-2),-2,-1),-1,4)
  g.end(ob,g.vec('SCALE',g.vec('SUBTRACT',dst,g.pos,0,4),field('use',w,'FLOAT',0,2),2,4),True)
  ob.data.update();ob.update_tag();C.view_layer.update()
if __name__=='__main__':
 import fair541 as seatStars
 s,o=load541();seatStars.delta(s,o);seatStars.apply(s,o)
 for f in (171,0,.5,1,1.5,2,2.5,3,4,16,37,73,74.5,80,90,130,149,160,170):
  s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
  for n,cuff,spans in pairs:
   v,t=b16.geom(o[n],dg);p,f0=b16.geom(o[cuff],dg);tree=b16.tree(p,f0)
   for lo,hi in spans:
    r=t[(t.min(1)>=lo)&(t.max(1)<hi)]
    z=b16.hits(tree,b16.tree(v,r))
    u=b16.selfcheck(b16.tree(v,r),r)
    if len(z):
     print(f,n,lo,len(z),len(u),np.unique(r[np.array(z)[:,1]])[:16],flush=True)
    if f in (1,37,171) and len(u)>0:print('selfdist',f,lo,np.min(np.linalg.norm(v[r[np.array(u)[:,0]]][:,:,None,:]-v[r[np.array(u)[:,1]]][:,None,:,:],axis=-1),axis=(1,2)))
    if f==1 and lo==0 and len(u):
     print('self',r[np.array(u)[:2]])
