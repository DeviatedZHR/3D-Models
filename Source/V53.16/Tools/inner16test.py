from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.15/Tools'))
from b15 import *
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools'));import inner16
s,o,_=get15('C1',False)
print([(a.name,a.data_type) for a in o['Dress'].data.attributes],flush=True)
inner16.apply(s,o)
if 'closure' in sys.argv:
 import closure16
 closure16.apply(s,o)
cache=np.load(R.parent/'V53.15/Temp/C1_dress.npz')['p']
r=np.load(R/'Tools/inner16.npz')['rims'];n=np.flatnonzero(np.sign(np.load(R/'Tools/inner16.npz')['base'][r,0])!=np.sign(np.load(R/'Tools/inner16.npz')['base'][r[0],0]))[0];ip=np.r_[np.roll(r[:n],1),np.roll(r[n:],1)];inn=np.r_[np.roll(r[:n],-1),np.roll(r[n:],-1)]
L=lambda x:np.linalg.norm(x,axis=-1)
for j in [171,37,130,160,13,0,145,85,16.625,57.25]:
 s.frame_set(int(j),subframe=j%1);dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,'Dress 0940 0972 Facing 0937 0938 0939 0943'.split());tr={n:tree(v,t)for n,(v,t)in obj.items()};v,f=obj['Dress']
 print(j,len(v),len(f),len(selfcheck(tr['Dress'],f)),{k:len(hits(tr['Dress'],bt))for k,bt in tr.items()if k!='Dress'},'coat self',len(selfcheck(tr['0940'],obj['0940'][1])),flush=True)
 t=v[r];a=v[ip]-t;b=t-v[inn];an=np.degrees(np.arccos(np.clip((a*b).sum(1)/L(a)/L(b),-1,1)))
 print('turn',np.percentile(an,[50,90,95,99,100]),int((an>25).sum()),'old',np.max(abs(v[6666:8790]-cache[int(j),6666:8790])))
 if j==37:print('peak',r[an>24],v[r[an>24]])
 if j==171:
  fv,ff=obj['Facing']
  ig=np.array(hits(tr['Dress'],tr['Facing']))
  print(o['Facing'].name,fv.min(0),fv.max(0),[(m.name,m.type) for m in o['Facing'].modifiers])
  if len(ig):print(ig,v[f[ig[:,0]]].mean(1))
  np.savez(R/'Temp/innerCheck16.npz',p=v,f=f,fv=fv,ff=ff,ig=ig,bv=obj['0972'][0])
