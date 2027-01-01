from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
s,o,src=get16('D1',True)
label='trial'
obs="0610 0727 0611 0728 0612 0729 Facing Dress 0940 0972 0973 Cascade Middle Turn 0953".split()
issues=[];rows=[]
for f in [171,37,130,145.125,145.25,136,141,142,148,149,150,155,160,165,16.625,57.25,100,20,118,85,135,30,10,55,113,125,137,144,147,154,158,159,162,163,164,166,168,170]:
 s.frame_set(int(f),subframe=float(f%1));dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,obs);tr={n:tree(v,t)for n,(v,t)in obj.items()}
 q={'frame':f}
 for ex in s.objects:
  if ex.get('binding13'):
   vp,fp=geom(ex,dg);bt=tree(vp,fp)
   for name in ['0972','0940']:
    q['binding_'+name]=len(hits(bt,tr[name]))
   q['binding_self']=len(selfcheck(bt,fp))
   if 'Facing' in o:q['binding_Facing']=len(hits(bt,tree(*geom(o['Facing'],dg))))
  if not ex.get('waist13'):continue
  vp,fp=geom(ex,dg);bt=tree(vp,fp)
  for name in ['Dress','0940','0972','0973','Cascade','Middle','Turn']:
   q['lining_'+name]=len(hits(bt,tr[name]))
  q['lining_self']=len(selfcheck(bt,fp))
 for n in ['Dress','0940','0973','Cascade']:
  p,t=obj[n];z=selfcheck(tr[n],t)
  if len(z):
   l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(p[l[:,:,None]]-p[h[:,None,:]],axis=3).min((1,2))>.0005]
  q[n]=len(z)
 for a,b in [('Dress','Facing'),('Dress','0940'),('Dress','0972'),('Dress','0973'),('0940','0972'),('0940','0973'),('0972','0973'),('Cascade','0940'),('Cascade','Dress'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]+[(aa,bb)for aa in ['0610','0727']for bb in ['0972','0973','Dress']]:
  q[a+'_'+b]=len(hits(tr[a],tr[b]))
 err={n:v for n,v in q.items()if n!='frame' and v}
 for n,l,r in [('0610','0611','0612'),('0727','0728','0729')]:
  at=[len(hits(tr[n],tr[k]))for k in ('0940',l,r)]
  q[n]=at
  if min(at)==0:err[n]=at
 if f in [37,171,145.125,145.25,160]:
  p,ff,_=indexed(o['0940'],dg);print(f, np.linalg.norm(p[506]-p[509]),np.linalg.norm(p[254]-p[250]),flush=True)
 if err:
  print('flag',f,err,flush=True);issues.append([f,err])
 q['zDress']=float(obj['Dress'][0][:,2].min());q['z0940']=float(obj['0940'][0][:,2].min());rows.append(q)
 if len(rows)%50==0:print(len(rows),flush=True)
print('total',len(rows),len(issues),flush=True)
(temp/(label+'sub'+(sys.argv[-1] if sys.argv[-1] in ('0','1') else '')+'.json')).write_text(json.dumps(dict(rows=rows,issues=issues)))
