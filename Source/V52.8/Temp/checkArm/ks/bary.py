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

s=S['UD3'];camera(s,'35')
dg=C.evaluated_depsgraph_get();cam=s.camera;mat=np.array(cam.calc_matrix_camera(dg,x=816,y=1116)@cam.matrix_world.inverted())
def uv(p):
 a=(p*.001)@mat[:3,:3].T+mat[:3,3];return a[:,:2]*[408,-558]+[408,558]
for k in ['0958','0954','0000']:
 p,f=M['UD3'][k];pp=uv(p)
 print(k,rnd([pp.min(0),pp.max(0)]))
def aa(k):
 T=tra('UD3',k)@np.linalg.inv(tra('RD3',k));return np.degrees(np.arccos((T[:3,:3].trace()-1)*.5))
for b in ['V36-Rigid-Shoulder.R','DEF-Shoulder.R','DEF-UpperArm_1.R','V36-Rigid-UpperArm_1.R']:
 print(b,aa(b))
for k,codes in [('0958',['0937','0940','0954']),('0954',['0939']),('0000',['0938'])]:
 p,f=M['RD3'][k];print(k)
 for j in codes:
  x,q=M['RD3'][j]
  tj=BVHTree.FromPolygons(x.tolist(),q.tolist(),all_triangles=True)
  i=np.argmin([tj.find_nearest(y)[3]for y in p]);u,v,jd,d=tj.find_nearest(p[i]);face=q[jd]
  a=np.linalg.lstsq(np.c_[x[face],np.ones(3)].T,np.r_[np.array(u),1],rcond=None)[0];a/=a.sum()
  print(j,i,face,rnd(a),weights(O['RD3'][j],face))
  for n in M:
   pn,fn=M[n][k];xn,qn=M[n][j];pt=a@xn[face]
   print(' ',n, round(np.linalg.norm(pn[i]-pt),4),rnd(pt),rnd(pn[i]))
def compare():
 for n in ['RH0','RR2','RC1','RC2','RC3','RD1','RD2','RD3','AH0','AR2','AD3','UH0','UR2','UC1','UC2','UC3','UD1','UD2','UD3']:
  s=S[n];m=meshes(s)
  print(n,'0958',oblist(s)['0958'].name,'max delta',max(np.max(abs(m[k][0]-M[n[0]+'D3'][k][0])) for k in ['0958','0954','0000','0938','0939']), '0937 max', np.max(abs(m['0937'][0]-M[n[0]+'D3']['0937'][0])))
compare()
