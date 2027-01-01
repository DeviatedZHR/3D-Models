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

M={c:meshes(S[c])for c in ['RD3','AD3','UD3']}
O={c:oblist(S[c])for c in M}
def tra(c,b):
 a=arm(S[c]);return np.asarray(a.matrix_world@a.pose.bones[b].matrix@a.data.bones[b].matrix_local.inverted()@a.matrix_world.inverted())
def tr(m,p):return p@m[:3,:3].T+m[:3,3]*1000

def boneW(o,i,frac):
 m={}
 for v,w in zip(i,frac):
  for e in o.data.vertices[int(v)].groups:
   k=o.vertex_groups[e.group].name;m[k]=m.get(k,0.)+e.weight*w
 return {k:round(float(z),5)for k,z in m.items()if z>1e-5}
def point(k,j,c):
 p,f=M[c][k];x,q=M[c][j]
 t=BVHTree.FromPolygons(x.tolist(),q.tolist(),all_triangles=True)
 i=np.argmin([t.find_nearest(v)[3]for v in p]);u,v,jd,d=t.find_nearest(p[i]);face=q[jd]
 a=np.linalg.lstsq(np.c_[x[face],np.ones(3)].T,np.r_[np.array(u),1],rcond=None)[0];a/=a.sum()
 r=dict(vertex=int(i),face=face.tolist(),weights=boneW(O[c][j],face,a),coordinates=a.tolist(),meas={})
 for n in M:
  pn,fn=M[n][k];xn,qn=M[n][j];pt=a@xn[face]
  r['meas'][n]=dict(fabric=pt.tolist(),ornament=pn[i].tolist(),distance=float(np.linalg.norm(pt-pn[i])))
 return r
dat={k+'-'+j:point(k,j,'RD3')for k,j in [('0958','0937'),('0958','0940'),('0000','0938'),('0954','0939')]}
for k,v in dat.items():print(k,v['weights'])
for c in M:
 a,b=[dat[k]['meas'][c]for k in ['0958-0937','0958-0940']]
 length=lambda g:np.linalg.norm(np.array(a[g])-np.array(b[g]))
 print(c,'L',length('fabric'),length('ornament'))
for c in M:
 print(c)
 armobj=arm(S[c])
 for side in 'RL':
  for name in ('DEF-Shoulder.','DEF-UpperArm_1.','DEF-Forearm_1.','DEF-Wrist.'):
   b=armobj.pose.bones[name+side]
   print(b.name,rnd(b.head*1000),rnd(b.tail*1000))
for k in ['0958','0954','0000']:
 o=O['UD3'][k]
 a=o.data.shape_keys.key_blocks['V525_RaiseFit'];t=np.array([np.asarray(y.co)-np.asarray(x.co)for x,y in zip(a.relative_key.data,a.data)])*1000
 print(k,'raise world',rnd(np.mean(t,0)@tra('UD3',next(iter(weights(o))))[:3,:3].T),'variation',np.ptp(t,0))
dump(path/'tracking.json',dat)
