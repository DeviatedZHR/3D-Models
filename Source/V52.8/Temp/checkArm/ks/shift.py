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

from validate import panels
sc=S['UD3']; C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
ob=arm(sc);obs=oblist(sc)
header=['0972','0937','0938','0939','0940','0943','0974','0958','0954','0000','0538','0010']
def pairs(m,i,j,bounds):
 p,f=m[i];x,q=m[j];a,b=trees[i],trees[j];hits=np.asarray(a.overlap(b))
 if not len(hits):return 0
 A=p[f[hits[:,0]]];B=x[q[hits[:,1]]]
 sel=np.min(np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=-1),axis=(1,2))>.002
 mid=(np.maximum(A.min(1),B.min(1))+np.minimum(A.max(1),B.max(1)))*.5
 if bounds: sel=sel&(mid[:,2]>1260)&(mid[:,2]<1450)
 return int(sel.sum())
tests=[('0972','0937'),('0972','0938'),('0972','0939'),('0972','0940'),('0972','0943'),('0972','0974'),('0538','0938'),('0538','0939'),('0538','0937'),('0010','0938'),('0010','0939'),('0938','0937'),('0939','0937'),('0538','0954'),('0538','0000')]
base=meshes(sc);results=[]
for fit in [1,0]:
 for amt in [50,40,30,20,10,0]:
  for side,sg in [('L',1),('R',-1)]:
   b=ob.pose.bones['DEF-Shoulder.'+side]
   Q=b.bone.matrix_local.to_3x3().normalized()
   b.location=Q.transposed()@Vector((sg*amt*.001,0,.002))
  for k in ['0972','0538','0000','0954','0958']:
   obs[k].data.shape_keys.key_blocks['V525_RaiseFit'].value=fit
  C.view_layer.update()
  m=meshes(sc)
  if fit==1 and amt==50:print('maxDelta',max(abs(m[k][0]-base[k][0]).max() for k in header))
  trees={k: BVHTree.FromPolygons(m[k][0].tolist(),m[k][1].tolist(),all_triangles=True) for k in header}
  matrix={i+'-'+j:pairs(m,i,j,i=='0972')for i,j in tests}
  diag={k:len(v)for k,v in panels({k:(p*.001,f)for k,(p,f)in m.items()}).items()}
  near={i+'-'+j:round(metric(comp(m,i),comp(m,j))['mm'],4)for i,j in [('0958','0937'),('0958','0940'),('0958','0939'),('0954','0939'),('0000','0938')]}
  headspan=float(abs(ob.pose.bones['DEF-Shoulder.R'].head.x)*2000)
  shoulderwidth=float(abs(ob.pose.bones['DEF-Shoulder.R'].tail.x)*2000)
  print(fit,amt,round(headspan,1),round(shoulderwidth,1),diag,{k:v for k,v in matrix.items()if v},near,flush=True)
  results.append(dict(fit=fit,amount=amt,headspan=headspan,shoulderwidth=shoulderwidth,overlap=matrix,panels=diag,distances=near))
dump(path/'shift.json',results)
