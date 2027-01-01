from pathlib import Path
import sys, numpy as np, json, math
sys.dont_write_bytecode=True
D=Path('D:/model/V52.8');path=Path(__file__).parent
sys.path.insert(0,str(D/'Tools'))
from rig import *
from validate import meshdata,getid
from mathutils.bvhtree import BVHTree
load(dst)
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
s=S['AR2'];C.window.scene=s;pose.apply_pose(s,0)
o=oblist(s)
print('setup',sl.setup(s))
r=oblist(S['RR2'])
extras={}
for k in '0972 0940 0941 0942 0943 0937 0938 0939 0956'.split():
 a=r[k];b=o[k]
 if not a.data.shape_keys or not a.data.shape_keys.key_blocks.get('V523_RelaxFit'):continue
 if not b.data.shape_keys:b.shape_key_add(name='Basis',from_mix=False)
 src=a.data.shape_keys.key_blocks['V523_RelaxFit'];dst=b.shape_key_add(name='T',from_mix=False)
 def coords(h):
  x=np.empty((len(h.data),3),'f');h.data.foreach_get('co',x.ravel());return x
 delta=coords(src)-coords(src.relative_key)
 dst.data.foreach_set('co',(coords(dst.relative_key)+delta).ravel())
 print(k,'d',round(1000*np.linalg.norm(delta,axis=1).max(),3))
 extras[k]=dst
checks='0958-0937 0958-0940 0958-0939 0958-0954 0954-0939 0000-0938 0954-0937 0958-0972 0954-0972 0000-0972 0937-0972 0938-0972 0939-0972 0943-0972 0937-0938 0937-0939  0940-0972'.split()
for fr in [0,1,2,3,4,5,6,7,73,74,75,76,77,78,79,80,85]:
 for k,h in extras.items():
  val=0. if fr==0 else max(0.,min(1.,(pose.config(fr,'R')[1])/18))
  h.value=val

 pose.apply_pose(s,fr)
 dg=C.evaluated_depsgraph_get()
 ks=set('-'.join(checks).split('-'));m={k:sl.geom(o[k].evaluated_get(dg)) for k in ks}
 m={k:(q*1000,f) for k,(q,f)in m.items()}
 trees={k:BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)for k,(p,f)in m.items()}
 a=m['0937'][0];p=a[49]*.43+a[48]*.57-m['0940'][0][190];print(fr,round(p[2]/np.linalg.norm(p),2),end=' ')
 for k in checks:
  i,j=k.split('-');n=len(trees[i].overlap(trees[j]))
  if n: print(k,'*'+str(n),end=' ')
  elif k in checks[:2]:
   p=m[i][0];ds=np.array([trees[j].find_nearest(a)[3]for a in p])
   print(k,round(ds.min(),2),round(np.median(ds),2),end=' ')
 print(flush=True)
