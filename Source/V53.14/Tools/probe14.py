from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from b14 import *
s,o,src=get14('B1','disk'not in sys.argv)
seq=[float(a)for a in sys.argv[sys.argv.index('--')+1:]if a.replace('.','').isdigit()]or[171,37,130,160,85,13,140,150]
for f in seq:
 s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
 q={'dr':o['Dress'],'sk':o['0972'],'co':o['0940'],'fc':o['Facing'],'wa':next(ob for ob in s.objects if ob.get('waist13'))}
 dat={n:geom(a,dg)for n,a in q.items()};tr={n:tree(*v)for n,v in dat.items()}
 v,t=dat['dr']
 np.savez(temp/('trial'+str(f)+'.npz'),**{k+t:x for k in q for t,x in zip(('p','f'),dat[k])})
 if f==171:print('base delta',abs(v-np.load(home/'Tools/dress14.npz')['base']).max())
 out=[]
 for a,b in [('dr','sk'),('dr','wa'),('dr','co'),('dr','dr'),('co','co'),('dr','fc'),('co','sk'),('co','wa')]:
  pairs=hits(tr[a],tr[b])if a!=b else selfcheck(tr[a],dat[a][1])
  if len(pairs):
   pp=np.array(pairs);p,ff=dat[a];pt=p[ff[pp[:,0]]].mean(1)
   out.append(f'{a}-{b} {len(pp)} '+str(pt.min(0).round().astype(int).tolist())+str(pt.max(0).round().astype(int).tolist())+' '+str(pp[:3].tolist()))
 print(f,'; '.join(out),flush=True)

