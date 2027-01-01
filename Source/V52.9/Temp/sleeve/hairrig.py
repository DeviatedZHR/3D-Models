from pathlib import Path
import sys, numpy as np, json, math
sys.dont_write_bytecode=True
D=Path('D:/model/V52.8');path=Path(__file__).parent
sys.path.insert(0,str(D/'Tools'))
from rig import *
from validate import meshdata,getid
from mathutils.bvhtree import BVHTree
load(Path('D:/model/V52.9/Temp/test2.blend'))
S={sc['trial']:sc for sc in B.scenes}
def meshes(s):return {k:(v[0]*1000,v[1])for k,v in meshdata(s).items()}
def weights(ob,ids=None):
 g={};ct=0
 for i in range(len(ob.data.vertices)) if ids is None else ids:
  ct+=1
  for v in ob.data.vertices[i].groups:
   if v.weight<0.000001:continue
   n=ob.vertex_groups[v.group].name
   g[n]=g.get(n,0)+v.weight
 return {n:round(g[n]/ct,4) for n in sorted(g,key=lambda x:-g[x])if g[n]/ct>1e-4}
def oblist(s):return {getid(o):o for o in s.objects if o.type=='MESH'}
def arm(s):return next(o for o in s.objects if o.type=='ARMATURE')
def triangles(g):
    a,ind=np.unique(g.reshape(-1,3),axis=0,return_inverse=True)
    faces=ind.reshape(-1,3)
    tree=BVHTree.FromPolygons(a.tolist(),faces.tolist(),all_triangles=True)
    edges=np.unique(np.sort(np.stack((faces.ravel(),np.roll(faces,-1,axis=1).ravel()),axis=-1),axis=1),axis=0)
    return a,tree,a[edges]

def metric(aa,bb):
    # A minimum of two disjoint triangle soups occurs at vertex-face
    # or edge-edge. Explicit overlap handles crossing triangles separately.
    p,A,ea=aa;q,B,eb=bb
    overlaps=A.overlap(B)
    if overlaps:return dict(mm=0.,overlap_pairs=len(overlaps))
    best=float("inf")
    for rev,pnts,target,dst in [(False,p,q,B),(True,q,p,A)]:
        if rev:
            delta=np.maximum(np.maximum(target.min(0)-pnts,pnts-target.max(0)),0.)
            pnts=pnts[(delta*delta).sum(axis=1)<(best+.002)**2]
        for pt in pnts:
            x,_,idx,d=dst.find_nearest(pt)
            if d is None:continue
            if d<best:
                best=float(d);ax,bx=(np.array(x),pt) if rev else (pt,np.array(x))
    # All edge pairs with mutually separated bounding boxes have a known lower bound.
    # The .002 mm margin accounts for the single-precision BVH above.
    amin=ea.min(1);amax=ea.max(1);bmin=eb.min(1);bmax=eb.max(1)
    sep=lambda l,r,u,v:np.maximum(np.maximum(l-v,u-r),0.)
    sq=lambda x:np.sum(x*x,axis=-1)
    dot=lambda a,b:np.sum(a*b,axis=-1)
    lo=sq(sep(amin,amax,bmin.min(0),bmax.max(0)))<(best+.002)**2
    ea=ea[lo];amin=amin[lo];amax=amax[lo]
    if len(ea):
        ok=sq(sep(bmin,bmax,amin.min(0),amax.max(0)))<(best+.002)**2
        eb=eb[ok];bmin=bmin[ok];bmax=bmax[ok]
        # Compute exact pairwise box separation in small chunks.
        for start in range(0,len(ea),48):
            s=slice(start,start+48)
            mask=sq(sep(amin[s,None,:],amax[s,None,:],bmin,bmax))<(best+.002)**2
            i,j=np.where(mask)
            if not len(i):continue
            a0,a1=ea[start+i].transpose(1,0,2);b0,b1=eb[j].transpose(1,0,2)
            u=a1-a0;v=b1-b0;w=a0-b0
            a=sq(u);c=sq(v);b=dot(u,v);d=dot(u,w);e=dot(v,w)
            det=a*c-b*b
            det[det<=1.e-16]=np.nan
            r=(b*e-c*d)/det;t=(a*e-b*d)/det
            keep=(r>0)&(r<1)&(t>0)&(t<1)
            if not keep.any():continue
            pa=a0[keep]+r[keep,None]*u[keep];pb=b0[keep]+t[keep,None]*v[keep]
            dist=sq(pa-pb);idx=np.argmin(dist)
            if dist[idx]<best**2:best=float(np.sqrt(dist[idx]));ax=pa[idx];bx=pb[idx]
    assert math.isfinite(best)
    return dict(mm=float(np.linalg.norm(ax-bx)),source=ax.tolist(),target=bx.tolist(),overlap_pairs=0)

def comp(m,k):
 p,f=m[k];return triangles(p[f])
def rnd(a):return np.array(a).round(3).tolist()
def mod(o):return [[m.name,m.type] for m in o.modifiers]
def stats(pts,t):
 d=np.asarray([t.find_nearest(p)[3]for p in pts]);return rnd(np.quantile(d,[0,.05,.5,.95,1]))
def bone(b):return [b.parent.name, rnd(b.head*1000),rnd(b.tail*1000),rnd(b.matrix.to_quaternion())]

sys.path.insert(0,'D:/model/V52.9/Tools')
import pose529 as pose,sleeve529 as sl
s=S['E2'];C.window.scene=s;s.frame_set(0);C.view_layer.update()
o=oblist(s)

checks='0958-0937 0958-0940 0958-0939 0958-0954 0954-0939 0000-0938 0954-0937 0958-0972 0954-0972 0000-0972 0937-0972 0938-0972 0939-0972 0943-0972 0937-0938 0937-0939  0940-0972'.split()

import json
checks+=['0954-0940','0958-0943','0000-0937','0954-0943','0000-0943','0954-0000','0954-0538','0000-0538','0958-0538','0938-0538','0939-0538','0937-0538','0938-0010','0939-0010','0943-0538']
records={};np.set_printoptions(precision=3,suppress=True)

def ss(t):r=np.clip(t,0,1);return r*r*(3-2*r)
h=o['0538'];p=sl.vertices(h)*1000;x,y,z=p.T
def tr(h):
 a=np.empty((len(h.data),3),'f');h.data.foreach_get('co',a.ravel());return a
sh=next(a for a in h.data.shape_keys.key_blocks if '529' in a.name)
ori=tr(sh)
kt=['0937','0938','0939','0954','0958','0000','0010','0972']
for amount in [24,27]:
 dst=ori.copy();dst[:,0]+=.001*amount*ss((-x-79)/27)*ss((1490-z)/34)*ss((y+46)/21)*ss((67-y)/54)
 sh.data.foreach_set('co',dst.ravel());h.data.update();C.view_layer.update()
 print('test',amount)
 for fr in range(16,38):
  s.frame_set(fr);C.view_layer.update();dg=C.evaluated_depsgraph_get()
  m={k:sl.geom(o[k].evaluated_get(dg))for k in kt+['0538']};m={k:(a*1000,b)for k,(a,b)in m.items()}
  v,f=m['0538'];bt=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  for k in kt:
   q,j=m[k];tree=BVHTree.FromPolygons(q.tolist(),j.tolist(),all_triangles=True)
   hits=np.asarray(bt.overlap(tree))
   if len(hits):
    ii=np.unique(f[hits[:,0]])
    print(fr,k,len(hits),np.round(p[ii].min(0),1),np.round(p[ii].max(0),1))
