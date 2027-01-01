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

def read(f):
 s.frame_set(f);C.view_layer.update();dg=C.evaluated_depsgraph_get()
 return {k:(a*1000,b)for k in ks for a,b in [sl.geom(o[k].evaluated_get(dg))]}
def hits(m,i,j):
 p,q=m[i];x,h=m[j]
 a,b=[BVHTree.FromPolygons(v.tolist(),u.tolist(),all_triangles=True) for v,u in [m[i],m[j]]]
 res=np.asarray(a.overlap(b))
 if not len(res):return []
 u,v=res.T
 d=np.linalg.norm(p[q[u]][:,:,None,:]-x[h[v]][:,None,:,:],axis=-1).min((1,2))
 return res[d>.002]
ks=['0938','0940','0937','0972','0943','0000','0941']
for lev in ['source','disableGN','fullleft']:
 if lev=='disableGN':
  for h in o['0938'].modifiers:
   if h.name.startswith('529'):h.show_viewport=False
 if lev=='fullleft':
  for h in o['0938'].modifiers:
   if h.name.startswith('529'):h.show_viewport=True
  for k in ['0938','0941']:
   keys=o[k].data.shape_keys
   keys.animation_data_clear()
   keys.key_blocks['V523_RelaxFit'].value=1.
 for f in [1,77,78,79,80,83,85,97,104,105]:
  m=read(f);h=hits(m,'0940','0938')
  print(lev,f,round(o['0938'].data.shape_keys.key_blocks['V523_RelaxFit'].value,2),len(h),{j:len(hits(m,j,'0938'))for j in ['0937','0972','0000','0941']})
  if len(h) and f==85:
   a=m['0940'][1][h[:,0]];b=m['0938'][1][h[:,1]];print('inds',np.unique(a),np.unique(b));print('xyz',rnd([m['0938'][0][b].min((0,1)),m['0938'][0][b].max((0,1))]))
