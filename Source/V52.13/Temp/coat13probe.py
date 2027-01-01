import sys,json
import numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd().parent/'V52.12/Tools'))
from core12 import *
r=Path('../V52.12')
s=dict(np.load(r/'Temp/T1.npz'));labels=s['ids'][s['part']]
film=np.load(r/'Temp/filmT1.npy',mmap_mode='r')
tris=np.load(r/'Temp/trisT1.npy',mmap_mode='r')
hits=json.loads((r/'Audit/fullhits.json').read_text('utf8'))['models']['T1']
def part(n):
 ix=np.flatnonzero(labels==n);f=np.flatnonzero(labels[tris[0,:,0]]==n)
 return film[:,ix[0]:1+ix[-1]],tris[:,f[0]:1+f[-1]]-ix[0]
v,f=part('0940')
def edges(f): return np.unique(np.sort(np.concatenate([f[:,mask]for mask in [(0,1),(1,2),(2,0)]]),axis=1),axis=0)
def dist(v,e):return np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
from mathutils.bvhtree import BVHTree
def tree(v,f):return BVHTree.FromPolygons((v*.001).tolist(),f.tolist(),all_triangles=True)
def hit(p,t,q=None,s=None):
 a=tree(p,t)
 if q is None:q=p;s=t;b=a
 else:b=tree(q,s)
 j=np.asarray(a.overlap(b),dtype='i').reshape((-1,2))
 if b is a:
  j=j[j[:,0]<j[:,1]]
  j=j[~(t[j[:,0],:,None]==s[j[:,1],None,:]).any((1,2))]
 if len(j):j=j[np.linalg.norm(p[t[j[:,0]]][:,:,None]-q[s[j[:,1]]][:,None,:],axis=3).min((1,2))>.002]
 return j

for i in [18,103,120,123,126,130,140,144,150,155,160]:
 j=hit(v[i],f[i]);print(i,'pairs',len(j))
 for a,b in j[:4]:
  ia,ib=f[i,a],f[i,b]
  print(ia,ib,v[0,ia].mean(0).round(),v[0,ib].mean(0).round(),v[i,ia].mean(0).round())
for n,fs in {'0941':[136,138],'0953':[143,146,150,167],'0937':[37,130,150]}.items():
 q,g=part(n)
 for i in fs:
  j=hit(v[i],f[i],q[i],g[i]);ids0=np.unique(f[i,j[:,0]]);other=np.unique(g[i,j[:,1]])
  a=v[0,ids0];b=q[0,other]
  print(n,i,len(j),ids0[:6],a.min(0).round(),a.max(0).round(),b.min(0).round(),b.max(0).round())
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc)
for n in ['0940','0953']:
 o=ob[n];print(n,[(k.name,k.type)for k in o.modifiers]);print([(i,k.name)for i,k in enumerate(o.data.shape_keys.key_blocks)])
for i in [0,1,13,18,37,103,118,120,123,126,130,136,138,140,144,150,155,160,167]:
 activate(sc,i);bs=rigof(sc).pose.bones
 ctrls=[]
 for s in 'LR':
  a,b,c=[np.array(bs['DEF-'+n+'.'+s].head)*1000 for n in ['UpperArm_1','Forearm_1','Wrist']]
  ctrls+=list(np.round([*(b-a),*(c-b)]))
 print(i,np.array(ctrls).astype(int),[(k,round(a.value,2))for k,a in enumerate(ob['0940'].data.shape_keys.key_blocks) if abs(a.value)>.02])
