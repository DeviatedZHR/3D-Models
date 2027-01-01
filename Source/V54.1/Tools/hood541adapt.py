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
 v['0943']=np.zeros((172,216,3))
 for j in dict.fromkeys([171,37,130,160,*range(172)]):
  s.frame_set(j);dg=C.evaluated_depsgraph_get()
  for k in K:v[k][j],f[k]=b16.geom(o[k],dg)
  if j==171:print('actual',v['0943'][171,208:],flush=True)
  if j==160:
   np.savez(T/('hood'+ch+'Few.npz'),**{k:w[[171,37,130,160]] for k,w in v.items()})
   if 'few'in ch:sys.exit()
else:
 n=h.fdir(A['Dress'])
 for k in K[:2]:
  w=np.load(T/('hood'+ch.split('few')[0]+'shift.npy'))[:1056] if k=='0937'else np.load(T/('hood'+ch.split('few')[0]+'shift.npy'))[1056:];M=A['0937'][:,578]*.65+A['0937'][:,579]*.35;G=np.sum((A['Dress'][:,9436]-M)*n,1)
  amp=np.clip(.944-(22.95-G)*.062,.74,.944) if k=='0937' else np.full(172,.944)
  v[k]+=n[:,None,:]*w[None,:,None]*amp[:,None,None]
 from mathutils.kdtree import KDTree
 for k in K[:2]:
  a=A[k][171]
  m=np.linalg.norm(A['0943'][171,:,None]-a[None],axis=2)
  idx=np.where(m.min(1)<.0005)[0]
  v['0943'][:,idx]=v[k][:,m[idx].argmin(1)]
 v['0943']=np.concatenate([v['0943'],v['0940'][:,h.B],v['0937'][:,h.U]],axis=1)
 f['0943']=np.vstack([f['0943'],h.F])
np.savez(T/('hood'+ch+'.npz'),**v)
seam=np.concatenate([v['0943'][:,[33,208,209,210,211,212,63]]-v['0940'][:,[15,*h.B,985]],v['0943'][:,[32,213,214,215,62]]-v['0937'][:,[559,*h.U,450]]],axis=1)
print('seam',np.linalg.norm(seam,axis=2).max())
for k,x in v.items():A[k]=x
def bvh(k,j):return b16.tree(A[k][j],f[k])
def unique(k,l,j):
 x=np.asarray(b16.hits(tr[k],tr[l]),int).reshape(-1,2)
 ds=np.linalg.norm(A[k][j,f[k][x[:,0]]][:,:,None]-A[l][j,f[l][x[:,1]]][:,None,:],axis=3)
 return x[ds.min((1,2))>.0005]
allct=[]
for j in dict.fromkeys([171,37,130,16,74,150,160,0,*range(172)]):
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
 if len(allct)<8 or (ct[0]+ct[1]+ct[2]+sum(ct[6:])):print(j,ct,flag,flush=True)
 allct.append(ct)
 if len(allct)==8 and 'few'in ch:break
print('total',np.sum(allct,0),flush=True)
