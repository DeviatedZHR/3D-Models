import numpy as np,bpy,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.16/Tools'))
import b16
a=dict(np.load(T/'collarraw.npz'))
V=np.load(T/'collartrial.npz')['out']
C=np.load(R.parent/'V53.16/Temp/D1_coat.npz')
D=np.load(R.parent/'V53.16/Temp/D1_dress.npz')
t=a['0937f']
for i in (171,37,130,16,145,150,160):
 for p in [a['0937'][i],V[i]]:
  bt=b16.tree(p,t);h=b16.selfcheck(bt,t)
  print('sample',i,'self',len(h),t[np.array(h,dtype='i').flatten()[:5]].tolist())
  for k,u,v in [('skin',a['0972'][i],a['0972f']),('Facing',a['Facing'][i],a['Facingf']),('0943',a['0943'][i],a['0943f']),('Dress',D['p'][i],D['f']),('coat',C['p'][i],C['f'][i])]:
   if v.ndim==3:v=v[i]
   g=b16.hits(bt,b16.tree(u,v)); 
   if len(g):print(k,len(g),t[np.array(g)[:5,0]].tolist())

