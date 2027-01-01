from pathlib import Path
import sys,bpy,numpy as np,json,time
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
import hood541 as h
ch=sys.argv[-1]
D=np.load(T/'hoodGeo.npz');A=dict(np.load(T/'hoodAnim.npz'));K=['0937','0940','0943']
f={k:D[k+'f'] for k in A}
v={k:np.array(A[k]) for k in K}
if ch.startswith('r'):
 s,o=load541('B1',out);h.apply(s,o)
 v['0943']=np.zeros((172,216,3));fs={k:[]for k in K}
 for j in dict.fromkeys([171,37,130,160,*range(172)]):
  s.frame_set(j);dg=C.evaluated_depsgraph_get()
  for k in K:v[k][j],f[k]=b16.geom(o[k],dg)
  for k in K:fs[k].append(f[k].copy())
  if j==171:print('actual',v['0943'][171,208:],flush=True)
  if j==160:
   np.savez(T/('hood'+ch+'Few.npz'),**{k:w[[171,37,130,160]] for k,w in v.items()})
   if 'few'in ch:sys.exit()
else:
 n=h.fdir(A['Dress'])
 for k in K[:2]:
  w=h.weight(k,v[k][171]);v[k]+=n[:,None,:]*w[None,:,None]
 from mathutils.kdtree import KDTree
 for k in K[:2]:
  a=A[k][171]
  m=np.linalg.norm(A['0943'][171,:,None]-a[None],axis=2)
  idx=np.where(m.min(1)<.0005)[0]
  v['0943'][:,idx]=v[k][:,m[idx].argmin(1)]
 v['0943']=np.concatenate([v['0943'],v['0940'][:,h.B],v['0937'][:,h.U]],axis=1)
 f['0943']=np.vstack([f['0943'],h.F])
np.savez(T/('hood'+ch+'.npz'),**v,**{k+'f':np.array(fs[k]) for k in K})
seam=np.concatenate([v['0943'][:,[33,208,209,210,211,212,63]]-v['0940'][:,[15,*h.B,985]],v['0943'][:,[32,213,214,215,62]]-v['0937'][:,[559,*h.U,450]]],axis=1)
print('seam',np.linalg.norm(seam,axis=2).max())
for k,x in v.items():A[k]=x
def bvh(k,j):return b16.tree(A[k][j],f[k])
def unique(k,l,j):
 x=np.asarray(b16.hits(tr[k],tr[l]),int).reshape(-1,2)
 ds=np.linalg.norm(A[k][j,f[k][x[:,0]]][:,:,None]-A[l][j,f[l][x[:,1]]][:,None,:],axis=3)
 return x[ds.min((1,2))>.0005]
allct=[]
for ix,j in enumerate(dict.fromkeys([171,37,130,160,*range(172)])):
 for k in K:f[k]=fs[k][ix]
 tr={k:bvh(k,j) for k in [*K,'Dress','0972']}
 ct=[];flag=[]
 for k in K:
  hits=b16.selfcheck(tr[k],f[k]);ct.append(len(hits))
  if len(hits):flag.append((k,'self',str(hits)[:85]))
  for l in ('Dress','0972'):
   hits=b16.hits(tr[k],tr[l]);ct.append(len(hits))
   if len(hits):flag.append((k,l,str(hits)[:85]))
 for k,l in [('0937','0940'),('0943','0940'),('0943','0937')]:
  hits=unique(k,l,j)
  if k=='0943':hits=hits[hits[:,0]>=199]
  ct.append(len(hits))
  if len(hits):flag.append((k,l,str(hits)[:140]))
 if len(allct)<8 or (flag and len(allct)<16):print(j,ct,flag,flush=True)
 allct.append(ct)
 if len(allct)==8 and 'few'in ch:break
print('total',np.sum(allct,0),flush=True)
