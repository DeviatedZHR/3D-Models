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


def report(sc,oo,frames,path=None):
 pts0,t,bary,gaps=observations(sc,oo)
 out=dict(poses={},angles=RAYS,points=int(len(t)),baseline=['0938','0939','0940','0943'],original_gap=np.percentile(gaps,[0,50,100]).round(3).tolist(),comparison=['Y3 without facing','Y3'],units='mm',gap='min, median, max nearest distance from protected samples to facing',rows='geometrically visible samples for each angle, facing off and on',order='azimuth relative to front, positive elevation looks down')
 for f in frames:
  activate(sc,int(f));dg=C.evaluated_depsgraph_get()
  v,ff=geom(oo['0972'],dg);co=others(oo,dg,['Facing']);face=tree(*geom(oo['Facing'],dg))
  pts=np.einsum('ijk,ij->ik',v[t],bary)
  a,b,c=v[t].transpose(1,0,2);normals=k.unit(np.cross(b-a,c-a))
  q=pts+normals*.03
  dist=np.array([face.find_nearest(pt)[3]for pt in pts])
  axis=np.array([face.ray_cast(pt,nm)[3]or 0 for pt,nm in zip(q,normals)])
  record=[]
  for az,e in RAYS:
   ang=direction(az,e)
   ids=np.flatnonzero(normals@np.array(ang)>1e-6)
   base=[i for i in ids if co.ray_cast(q[i],ang)[3]is None]
   remain=[i for i in base if face.ray_cast(q[i],ang)[3]is None]
   if remain:print('rem',az,e,pts0[remain].round(1).tolist()[:5],flush=True)
   record.append([len(base),len(remain)])
  r=np.array(record)
  print('F',f,'normal misses',sum(axis<=0),'total',r.sum(0),'max',r.max(0),'front',[record[RAYS.index([-15,e])] for e in [0,25,40]],'gap',np.percentile(dist,[0,50,100]).round(2),flush=True)
  out['poses'][str(f)]=dict(rows=record,total=r.sum(0).tolist(),max=r.max(0).tolist(),gap=np.percentile(dist,[0,50,100]).round(3).tolist(),miss=int(sum(axis<=0)))

 if path:path.write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')
 return out
if __name__=='__main__':
 sc,oo,src=get5311('Y3')
 for r in oo['Facing'].data.attributes['lay5311'].data:
  if r.value<.0002:r.value=.00006
 oo['Facing'].data.update();C.view_layer.update()
 shots=list(range(172)) if 'full' in sys.argv else [0,13,25,35,37,85,130,140,150,154,160,163,171]
 A11.mkdir(exist_ok=True)
 output=U11/('shoulderVisibility8.json' if 'full' in sys.argv else 'shoulderVisibility.json')
 report(sc,oo,shots,output)

