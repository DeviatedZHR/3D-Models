from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from hit535 import *
p=body();D=np.load(U/'offset.npy');V=v+D
b=np.load(U/'shorts.npz')
for k in ['Dress','0937','0940']:
 f=F[fl==k];g=tree(V,f)
 u=selfcheck(g,f)
 for mode,pair in [('skin',hits(g,tree(p,T))),('shorts',hits(g,tree(b['p'],b['f']))),('self',u)]:
  if not len(pair):continue
  i,j=pair.T;pts=v[f[i]].mean(1);res=V[f[i]].mean(1)
  if mode=='self':
   dis=lens(v[f[i]].mean(1)-v[f[j]].mean(1))
   adj=np.min(lens(V[f[i]][:,:,None]-V[f[j]][:,None,:]),axis=(1,2))
   i=i[adj>.01];pts=v[f[i]].mean(1);res=V[f[i]].mean(1)
  print(k,mode,len(i),np.column_stack([pts,res])[::max(1,len(i)//8)].round().astype(int).tolist())

