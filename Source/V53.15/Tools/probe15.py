import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

s,o,src=get15('C1','disk'not in sys.argv)
co=o['0940']
seq=[float(a)for a in sys.argv[sys.argv.index('--')+1:]if a.replace('.','').isdigit()]or[171,37,130,160,85,13,140,150,25,155,138,120]
for f in seq:
 s.frame_set(int(f),subframe=f%1);dg=C.evaluated_depsgraph_get()
 q={'dr':o['Dress'],'sk':o['0972'],'co':co,'fc':o['Facing'],'wa':next(ob for ob in s.objects if ob.get('waist13'))}
 dat={n:geom(a,dg)for n,a in q.items()};tr={n:tree(*v)for n,v in dat.items()}
 v,t=dat['co']
 np.savez(temp/('trial'+('%g'%f)+'.npz'),**{k+t:x for k in q for t,x in zip(('p','f'),dat[k])})
 out=[]
 for a,b in [('co','dr'),('co','co'),('co','sk'),('co','wa'),('dr','sk'),('dr','dr'),('dr','fc')]:
  pairs=hits(tr[a],tr[b])if a!=b else selfcheck(tr[a],dat[a][1])
  if len(pairs):
   pp=np.array(pairs);p,ff=dat[a];pt=p[ff[pp[:,0]]].mean(1)
   out.append(f'{a}-{b} {len(pp)} '+str(pt.min(0).round().astype(int).tolist())+str(pt.max(0).round().astype(int).tolist())+' ids '+str(np.unique(ff[pp[:,0]])[:14].tolist()))
 print(f,len(v),'; '.join(out),flush=True)

