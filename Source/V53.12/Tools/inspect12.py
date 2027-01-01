from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b12 import *
label='Z1' if 'Y5' not in sys.argv else 'Y5'
s,o,src=get12(label,'source' in sys.argv)
obs="0610 0727 0611 0728 0612 0729 Dress 0940 0972 0973 Cascade Middle Turn 0953".split()
issues=[];rows=[]
for f in [*range(132 if 'fast' in sys.argv else 0,172),*[j*.125 for j in range(130*8,171*8) if j%8]]:
 s.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,obs);tr={n:tree(v,t)for n,(v,t)in obj.items()}
 q={'frame':f}
 for n in ['Dress','0940','0973','Cascade']:
  p,t=obj[n];z=selfcheck(tr[n],t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[n]=len(z)
 for a,b in [('Dress','0940'),('Dress','0972'),('Dress','0973'),('0940','0972'),('0940','0973'),('0972','0973'),('Cascade','0940'),('Cascade','Dress'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]+[(aa,bb)for aa in ['0610','0727']for bb in ['0972','0973','Dress']]:
  q[a+'_'+b]=len(hits(tr[a],tr[b]))
 err={n:v for n,v in q.items()if n!='frame' and v}
 for n,l,r in [('0610','0611','0612'),('0727','0728','0729')]:
  at=[len(hits(tr[n],tr[k]))for k in ('0940',l,r)]
  q[n]=at
  if min(at)==0:err[n]=at
 if err:
  print('flag',f,err,flush=True);issues.append([f,err])
 rows.append(q)
 if len(rows)%50==0:print(len(rows),flush=True)
print('total',len(rows),len(issues),flush=True)
(audit/(label+'sub.json')).write_text(json.dumps(dict(rows=rows,issues=issues)))
