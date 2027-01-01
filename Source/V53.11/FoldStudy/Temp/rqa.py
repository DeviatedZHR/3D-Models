from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(FR/'Tools'))
sys.path.insert(0,str(FR/'Temp'))
s,o,src=get5311('Y3')

import importlib
rl=importlib.import_module(sys.argv[-1])
if 'orig'not in sys.argv:rl.apply(s,o,src)
activate(s,0);dg=C.evaluated_depsgraph_get()
pr=[(n,*geom(o[n],dg)) for n in ['Dress','0940','0953']]
np.savez(FR/'Temp'/'rqrest.npz',**{n+'v':v for n,v,t in pr},**{n+'t':t for n,v,t in pr})
fl=range(172)if 'all'in sys.argv else ([160]if 'single'in sys.argv else [150,153,154,155,156,157,158,159,160,161,162,163,164,165])
flags=[]
for f in fl:
 activate(s,f);dg=C.evaluated_depsgraph_get()
 obj=parts(o,dg,list(set(std+' 0972 0973 0959 0960 0961 0963 0958 0954 0000 Cascade Middle Turn 0952'.split()+rl.labels)))
 e,tr,log=checks(obj,True)
 for n,j in [('Cascade','Cascade'),('Cascade','Dress'),('Cascade','0940'),('0940','0973'),('Middle','Dress'),('Turn','Dress'),('0953','Dress')]+[(n,'Dress')for n in rl.anchors+rl.feathers]:
  a,b=obj[n];z=hits(tr[n],tr[j])if n!=j else selfcheck(tr[n],b)
  if len(z):
   v=a[b[z[:,0]]].mean(1);log.append([n+'_'+j,len(z),v.min(0).round().tolist(),v.max(0).round().tolist()])
 if log:flags.append([f,log]);
 if log:print(f,log,flush=True)
 if f in (153,154):
  q=obj['Dress']; a=q[1];m=selfcheck(tr['Dress'],a)
  delta=obj['Dress'][0]-np.load(FR.parent/'Temp/Y3.npy',mmap_mode='r')[f][:len(k.lab)][k.lab=='Dress']
  print('OFFSET',f,np.abs(delta[:,1]).max())
  p160=np.load(FR/'Temp/rearrear1orig.npz')['Dressv']
  for i in np.unique(a[m]):print(i,p160[i].round(3),delta[i].round(3))
 if f==160:
  c=np.array(src.matrix_world@src.pose.bones['左足D'].head)*1000;c[0]=0
  print('mount overlaps',[(n,len(hits(tr[n],tr['0940'])))for n in rl.anchors+rl.feathers if len(hits(tr[n],tr['0940']))])
  for n in ('Dress','0940'):
   v,t=obj[n]
   h=selfcheck(tr[n],t)
   if len(h):
    l,r=t[h[:,0]],t[h[:,1]];h=h[np.linalg.norm(v[l[:,:,None]]-v[r[:,None,:]],axis=3).min((1,2))>.0005]
   if len(h):
    print(n,'self',np.unique(t[h]).tolist()[:200])
    print('loc',(v[t[h[:,0]]].mean(1)-c).round().astype(int)[::max(1,len(h)//12)].tolist()[:13])
   for k0 in ['0972','0973']+(['0940'] if n=='Dress'else []):
    a=hits(tr[n],tr[k0]);vv=(v[t[a[:,0]]].mean(1)-c) if len(a) else []
    if len(vv):print(n,k0,len(vv),'loc',vv.round().astype(int)[::max(1,len(vv)//10)].tolist()[:11])
   print(n,'rear',[round(t[0].y-c[1],2) if t[0] else None for t in (tr[n].ray_cast((76.3,500,c[2]+zz),(0,-1,0))for zz in [210,180,160,140,120,102,80,55,20,0,-20,-40,-60,-80,-100])])
  np.savez(FR/'Temp'/('rear'+sys.argv[-1]+('orig'if 'orig'in sys.argv else '')+'.npz'),**{n+'v':v-c for n,(v,t)in obj.items()},**{n+'t':t for n,(v,t)in obj.items()})
print('FLAGCOUNT',len(flags),flush=True)
(FR/'Temp'/('rear'+sys.argv[-1]+('orig'if 'orig'in sys.argv else '')+'.json')).write_text(json.dumps(flags),'utf8')



