import numpy as np
import sys
from mathutils.bvhtree import BVHTree
a=dict(np.load('Temp/mountref.npz'));v,s,c,t,st,ct,l,R,w=(a[k]for k in 'v s c t st ct l R w'.split())
def b(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def get(p,mesh):
 out=np.array([[*q,*norm,i,d]for q,norm,i,d in map(mesh.find_nearest,p)])
 return np.column_stack([out,np.sum((p-out[:,:3])*out[:,3:6],axis=1)])

p0=w[0]
ax=np.array([-.675,-.0347,-.737]);ax/=np.linalg.norm(ax)
side=np.cross(ax,np.array([0.,-1.,0.]));side/=np.linalg.norm(side)
front=np.cross(ax,side)
def rad(z):
 q=z-p0
 return np.column_stack([q@ax,np.linalg.norm(q-np.outer(q@ax,ax),axis=1),np.degrees(np.arctan2(q@front,q@side))])
def normal(z):
 q=z-p0;d=q-np.outer(q@ax,ax)
 return d/np.linalg.norm(d,axis=1)[:,None]
z=dict(np.load('Temp/mount171.npz'))
v,s,c=[np.concatenate((q,z[k][None])) for k,q in zip('vsc',(v,s,c))]
def gap(z,tree):
 d=normal(z)
 return np.array([out[3]-60 if out[0] is not None else 999 for out in (tree.ray_cast(q+60*n,-n,120) for q,n in zip(z,d))])

def relief(z):
 g=rad(z)[:,2]
 n=normal(z)
 bset=np.isin(l,[0,1,7,8,9])
 h=np.interp(g,[-110,-102,-95,-90,-80,-70,-60,-50,-40,-30,-10,0,13,22,30,40,48,56,63,72,80,90],
               [20.,18.8,16.8,14.,8.9,3.6,2.9,3.,2.7,2.5,3.4,5.4,6.6,8.6,8.6,7.6,6.8,5.2,4.,2.2,2.3,2.2])
 d=n*h[:,None]
 for group,offset in [([2,3,4],2.04),([5,6],2.16)]:
  y=np.isin(l,group);d[y]=offset*normal(z[y].mean(0)[None])[0]
 return d
def fitted(z,g):
 r=z.copy()
 for group,offset in [([2,3,4],(-.75,-.50)),([5,6],(-3.25,-.78))]:
  y=np.isin(l,group);r[y]+=normal(z[y].mean(0)[None])[0]*np.dot(g,offset)
 r[np.isin(l,[0,1,7,8,9])] += np.dot(g,(-.76,0.))*normal(z[[845]])[0]
 return r
def posed(j):
 uf=(v[j]-v[0]);a1=v[1]-v[0];r=1. if j==171 else np.sum(a1*uf)/np.sum(a1*a1)
 return fitted(v[0]+d,(0.,1.) if j==171 else (r,0.))
d=relief(v[0]);import collections
def own(z):
 md=b(z,t)
 ids=np.array([(u,q)for u,q in md.overlap(md) if u<q and not len(set(t[u])&set(t[q]))],int).reshape(-1,2)
 diff=np.linalg.norm(z[t[ids[:,0]]][:,:,None]-z[t[ids[:,1]]][:,None],axis=-1).min((1,2))
 return t[ids[diff>.002]]
z=posed(0)

for j in [267,269,382,388,390]:
 print(j,z[j].round(6),np.flatnonzero(np.linalg.norm(z-z[j],axis=1)<.1))

