"""Pose-space tension redistribution with shared vertices along narrow folds."""
import numpy as np, bpy
from body12 import _base,_set,smooth
from sleeve12 import frame,mesh,points,spin,lengths
def apply(sc,ob,strength=1):
 o=ob['Dress'];arm=next(x for x in sc.objects if x.type=='ARMATURE')
 frame(sc,1);p=points(mesh(o))
 frame(sc,160);m=mesh(o);q=points(m);ed=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',ed.ravel())
 # Couple coincident and nearby facing walls of narrow, double-backed pleats.
 from mathutils.kdtree import KDTree
 tree=KDTree(len(p))
 for i,v in enumerate(p):tree.insert(v,i)
 tree.balance()
 pairs=[(i,j)for i,v in enumerate(p) if v[2]<1120 for _,j,dist in tree.find_range(v,5.) if j>i]
 a,b=ed.T;h,j=np.array(pairs).T
 l=lengths(p[b]-p[a]);n=len(p);r=np.zeros_like(q)
 def accum(a,b,m):return np.stack([np.bincount(a,s,minlength=n)-np.bincount(b,s,minlength=n)for s in m.T],1)
 cnt=np.bincount(np.concatenate([a,b,h,j]),minlength=n)
 w=smooth((1105-p[:,2])/79)*smooth((p[:,2]-750)/31)
 keep=smooth((lengths(p-[-103.,66.,1013.])-24.)/15.)
 w*=keep
 for it in range(125):
  v=q+r;d=v[b]-v[a];e=lengths(d)
  dr=accum(a,b,d*np.clip((e-1.72*l)/np.maximum(.1,e),0,.55)[:,None])
  dr+=.105*accum(a,b,r[b]-r[a])+.29*accum(h,j,r[j]-r[h])
  r+=.87*(dr-.020*r)/np.maximum(1,cnt[:,None])
  r*=w[:,None]
 M=spin(arm,o);iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.002)@M.transpose((0,2,1))
 delta=np.einsum('ijk,ik->ij',iv,r)
 frame(sc,0)
 for side,factor in [('L',smooth((p[:,0]+63)/126)),('R',smooth((63-p[:,0])/126))]:
  _set(o,arm,'白裙受力 '+side,'DEF-Thigh_1.'+side,_base(o),strength*delta*factor[:,None],'min(1,max(0,(-bend-.55)/.94))')
 frame(sc,0)
 return dict(max=float(lengths(r).max()),gain=strength)
