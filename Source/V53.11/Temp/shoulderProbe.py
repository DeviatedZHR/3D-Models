"""V53.11 shoulder visibility tests, no camera ray undersampling in azimuth.
For each of 911 protected surface samples and 120 directions compare Y3 with
the lining disabled and enabled, without altering intentional off-shoulder skin.
BVH treats visible mesh surfaces as opaque; shading and opacity maps not sampled.
Run in Blender with -- full to process frames 0..171, -- source for a fresh build.
"""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5311 import *
RAYS=[[a,e]for e in (0,25,40,60,-20)for a in range(-180,180,15)]
def direction(a,e):
 a,e=math.radians(a),math.radians(e);return [math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]

def observations(sc,oo):
 activate(sc,171);dg=C.evaluated_depsgraph_get()
 v,f=geom(oo['0972'],dg);b=tree(v,f)
 co=tree(*geom(oo['0937'],dg))
 shell=others(oo,dg,[],['0938','0939','0940','0943'])
 ixs=[];pts=[];dist=[];nr=[]
 for side in [-1,1]:
  for x in range(80,156):
   for y in range(-75,76):
    p,n,i,_=b.ray_cast([side*x,y,1600.],[0.,0.,-1.])
    if p is None or p.z<=1315:continue
    if n.z<0:n=-n
    a=co.ray_cast(p,[0.,0.,1.])[3]
    d=co.ray_cast(p,n)[3]
    if a is None or d is None:continue
    if shell.ray_cast(p,[0.,0.,1.],float(a)-.001)[3] is not None:continue
    if shell.ray_cast(p,n,float(d)-.001)[3] is not None:continue
    pts.append(list(p));ixs.append(i);dist.append(d);nr.append(list(n))
 pp,ii,dd,nn=map(np.asarray,(pts,ixs,dist,nr))
 tri=v[f[ii]];a,b,c=tri.transpose(1,0,2)
 m=np.stack([a-c,b-c,nn],axis=2)
 bary=(np.linalg.inv(m)@(pp-c)[:,:,None])[:,:2,0];bary=np.c_[bary,1.-bary.sum(1)]
 print('pool',len(pp),np.percentile(dd,[0,50,100]),flush=True)
 assert len(pp)==911
 return pp,f[ii],bary,dd
def others(oo,dg,skip,include=None):
 vs=[];ts=[];off=0
 for n,o in oo.items():
  if n in skip or (include is not None and n not in include):continue
  if o.type!='MESH' or o.hide_render:continue
  p,f=geom(o,dg)
  if not len(f):continue
  vs.append(p);ts.append(f+off);off+=len(p)
 return tree(np.vstack(vs),np.vstack(ts))



def probe(sc,oo,frames,path=None):
 p,t,bary,gaps=observations(sc,oo)
 for f in frames:
  activate(sc,f)
  fs=oo['Facing'];dg=C.evaluated_depsgraph_get()
  v,ff=geom(oo['0972'],dg);co=others(oo,dg,['Facing'])
  pts=np.einsum('ijk,ij->ik',v[t],bary)
  a,b,c=v[t].transpose(1,0,2);normals=k.unit(np.cross(b-a,c-a))
  q=pts+normals*.03
  ips=[]
  for az,e in RAYS:
   ang=direction(az,e)
   ids=np.flatnonzero(normals@np.array(ang)>1e-6)
   base=[i for i in ids if co.ray_cast(q[i],ang)[3]is None]
   for i in base:ips.append((i,ang,az,e))
  gaps=[]
  for off,bias in [(1,.115),(1,.065),(1,.035),(.98,.065),(.9,.065),(.8,.055),(.75,.065),(.70,.065),(.66,.055),(.56,.055),(.42,.055)]:
   a=fs.data.attributes['lay5311']
   for r in a.data:r.value=.001*(off if r.value>.00022 else bias)
   fs.data.update();C.view_layer.update()
   dg=C.evaluated_depsgraph_get();fmesh=tree(*geom(fs,dg))
   miss=[(i,az,e) for i,ang,az,e in ips if fmesh.ray_cast(q[i],ang)[3]is None]
   gaps.append(len(miss))
   for i,az,e in miss[:2]:print(f,off,bias,'miss',az,e,p[i], 'dot',normals[i]@np.array(direction(az,e)),'near',fmesh.find_nearest(q[i])[3],flush=True)
  print('F',f,'mm',gaps,flush=True)
if __name__=="__main__":
 sc,oo,src=get5311('Y3')
 probe(sc,oo,[int(i) for i in sys.argv[sys.argv.index('--')+1:]])

