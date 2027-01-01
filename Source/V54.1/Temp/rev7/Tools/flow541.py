from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
def apply(s,o,gain=.43):
 ob=o['0940']
 if ob.data.users>1:ob.data=ob.data.copy()
 a=np.load(ROOT541/'Tools/flow541.npz');old=a['flow'];new=old*a['mask'][:,None]+gain*a['change']
 mod=ob.data.attributes['KS16s_flow']
 mod.data.foreach_set('vector',(new*.001).astype('f').ravel());ob.data.update();ob.update_tag()
if __name__=='__main__':
 s,o=load541()
 import yoke541
 yoke541.apply(s,o)
 for gain in (.67,.45,.35,0.):
  apply(s,o,gain);C.view_layer.update()
  for f in [37,34]:
   s.frame_set(f);dg=C.evaluated_depsgraph_get()
   ob=b16.parts(o,dg,['0940','Dress','0972','Facing'])
   tr={name:b16.tree(*p)for name,p in ob.items()}
   err=[len(b16.hits(tr['0940'],tr[n]))for n in ('Dress','0972','Facing')]
   a,t=ob['0940'];z=b16.selfcheck(tr['0940'],t)
   if len(z):
    l,h=t[z[:,0]],t[z[:,1]];z=z[np.linalg.norm(a[l[:,:,None]]-a[h[:,None,:]],axis=3).min((1,2))>.0005]
   if sum(err[:2])+len(z)>0:print('flag',gain,f,err,len(z),flush=True)
   if err[0]:
    zz=np.array(b16.hits(tr['0940'],tr['Dress']))
    print('loc',np.unique(a[t[zz[:,0]]].reshape(-1,3).round(2),axis=0)[:15])
   if f==37:
    p,t,_=b16.indexed(o['0940'],dg);np.savez(ROOT541/f'Temp/study{gain}.npz',p=p,t=t)
  print(gain,'done',flush=True)
