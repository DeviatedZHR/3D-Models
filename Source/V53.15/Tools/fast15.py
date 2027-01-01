import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

a=np.load(temp/'raw.npz')
p=np.load(temp/'solve.npz')['p'].astype(float);t=a['f'];u=a['d'];f=a['t'];v=a['b'];h=a['bf']
seq=range(172) if 'full'in sys.argv else [171,37,31,130,160,85,13,140,150,25,155,138,120,32,136,147,157,163,167,75]
hitsall={}
for i in seq:
 co=tree(p[i],t[i]);out=[]
 for k,pairs in [('self',selfcheck(co,t[i])),('inner',hits(co,tree(u[i],f))),('skin',hits(co,tree(v[i],h)))]:
  if len(pairs):
   pp=np.asarray(pairs);ids=np.unique(t[i,pp[:,0]])
   if k=='self':ids=np.unique(t[i,pp])
   out.append(f'{k} {len(pp)} {ids[:15].tolist()}')
   hitsall[str(i)+k]=pp.tolist()
 if out:print(i,' '.join(out),flush=True)
(temp/'flags.json').write_text(json.dumps(hitsall))
print('flag count',len(hitsall))
