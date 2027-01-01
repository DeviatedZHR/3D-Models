import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foldbase import *
import rear,hip,tension
import measure
s,o,src=sourceF()
hip.apply(s,o,src);rear.apply(s,o,src)
if 'standing'in sys.argv:
 import restback;restback.apply(s,o,src)
if 'base'not in sys.argv:tension.apply(s,o,src)
fl=[0,171,150,153,154,155,156,157,158,159,160,161,162,163,164,165]
vv={}
for f in fl:
 activate(s,f);dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,list(set(std+' 0972 0973 0959 0960 0961 0963 0958 0954 0000 Cascade Middle Turn 0952 0953'.split())))
 e,tr,log=checks(obj,True)
 for n,j in [('Cascade','Cascade'),('Cascade','Dress'),('Cascade','0940'),('0940','0973'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]:
  z=hits(tr[n],tr[j])if n!=j else selfcheck(tr[n],obj[n][1])
  if len(z):log.append([n+'_'+j,len(z)])
 if log:print('ISSUE',f,log,flush=True)
 for name in ['Dress','0940','Cascade']:
  p,t=obj[name];v,tt,mp=indexed(o[name],dg)
  if log:
   for other in ['0972','0973','Dress','0940',name]:
    a=hits(tr[name],tr[other])if other!=name else selfcheck(tr[name],t)
    if len(a)>0:print(name,other,len(a),p[t[a[:,0]]].mean(axis=1).round().astype('i')[::max(1,len(a)//3)][:3].tolist())
  if f==0:vv[name]=(v,tt,measure.lines(v,tt))
  if f==160:
   u,tt,ll=vv[name];d=measure.lens(np.stack([u,v]),ll)
   e=k.edges(tt);a=u[e].mean(1);L=np.linalg.norm(u[e[:,0]]-u[e[:,1]],axis=1);r=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)/np.maximum(.001,L)
   print(name,'exceed',np.sum((L>1)&(r>2)),np.round(np.percentile(r[(L>1)&(a[:,2]<1080)],[5,95,99,100]),2))
   for lab in ['V','H']:
    vals=np.array([a for n,a in d.items()if n.startswith(lab)and a[0]>150]);print(lab,np.round(vals[:,1]/vals[:,0],2).tolist(),round(vals[:,1].sum()/vals[:,0].sum(),3))
print('done')
