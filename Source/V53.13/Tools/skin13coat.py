import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13fit import *
from b12 import checks
import skin13
sc,oo,src=get12('Z1')
p0=Path(__file__).with_name('skin13alt.npy')
W,limit=np.load(p0).T
if 'mask'in sys.argv:
 W*=1-step(75.,115.,-y)*step(90.,60.,abs(x))
 np.save(p0,np.c_[W,limit])
if 'old'not in sys.argv:skin13.apply(sc,oo,src)
deltas=[]
out=[]
for i in [36,38,37,35,39,34,40]if 'brief'in sys.argv else range(172):
 activate(sc,i);dg=C.evaluated_depsgraph_get()
 obj=parts(oo,dg,std+['0972','0959','0960','0961','0963','0958','0954','0000','Facing'] if 'brief' in sys.argv else ['0972','Dress','0940','0937','Facing'])
 if 'brief'in sys.argv:
  e,r,lo=checks(obj,True)
 else:
  g=obj['Dress'][1]
  r={l:tree(*obj[l])for l in ('0972','Dress','0940','0937','Facing')}
  h=selfcheck(r['Dress'],g);p=obj['Dress'][0]
  if len(h):h=h[np.linalg.norm(p[g[h[:,0]]][:,:,None,:]-p[g[h[:,1]]][:,None,:,:],axis=-1).min((1,2))>.0005]
  lo=[('Dress',len(h))]if len(h)else[]
  for n in ['0972','0940','0937']:
   h=hits(r[n],r['Dress'])
   if len(h):lo.append((n,len(h),g[h[0,1]].tolist()))
 if True:print('ISSUE',i,lo,flush=True)
 v=obj['Dress'][0];est=D[i]+dv[i]*W[:,None]
 tbi=r['0972']
 d=np.array([tbi.find_nearest(p)[3]for p in v[A0]])
 deltas.append(np.max(abs(est-v)))
 out.append(v)
 if i%20==0 or 'brief'in sys.argv:print('frame',i,deltas[-1],np.percentile(d,[50,95,100]).round(3),len(hits(r['Facing'],r['Dress'])),flush=True)
if not 'brief'in sys.argv:np.save(U/'skin13eval.npy',np.array(out))
print('DONE',np.max(deltas),flush=True)
