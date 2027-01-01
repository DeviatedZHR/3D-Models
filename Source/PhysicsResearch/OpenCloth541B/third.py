"""Add animated K2/Middle as a distinct, prescribed collision mesh for solver sensitivity tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
m.init()
a=m.pr['col'];b=m.full['mid']
f=np.vstack([a['f'],b['f']+a['p'].shape[1]]);p=np.concatenate([a['p'],b['p']],1)
np.savez(m.T/'pr_third.npz',p=p,f=f)
hits=[]
for i in range(172):
 t=m.tree(b['p'][i],b['f'])
 for k in ['in','out','col']:
  q=m.pr[k];n=len(t.overlap(m.tree(q['p'][i],q['f'])))
  if n:hits.append([i,k,n])
print('Original proxy vs. Middle',len(hits),hits[:14])
