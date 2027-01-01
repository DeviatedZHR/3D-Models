from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'V53.10/Tools'),str(R/'V53.9/Tools'),str(R/'V53.8/Tools')]
from ctx538 import *
import knee5310
R=Path(__file__).resolve().parents[2]
sc,oo,src=begin(next((R/'V53.9/Blender').glob('*.blend')),'W2')
skin=oo['0972'].copy()
for m in list(skin.modifiers):
 if m.type=='MASK':skin.modifiers.remove(m)
sc.collection.objects.link(skin)
fs=[0,150,160,162,140,171,156]
if 'all' in sys.argv:fs=range(172)
if 'part' in sys.argv:fs=[0,140]+list(range(149,172))
log=[];cache=[];socks=[]
key=['0972','0959','0960','0965','0966']
for lab in key:print(lab,[(x.name,x.type,x.show_viewport)for x in oo[lab].modifiers],flush=True)
if 'old' not in sys.argv:knee5310.apply(sc,oo,src)
for f in fs:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 ob=parts(oo,dg,key)
 p,t=ob['0972'];t=t[(p[t,2].min(1)<860)&(p[t,2].max(1)>230)&(np.abs(p[t,0]).min(1)<200)]
 tr=tree(p,t);sh=selfcheck(tr,t)
 e=[len(sh)]
 if len(sh):print('self',f,p[t[sh[:2,0]]].mean(1),flush=True)
 for lab in key[1:]:
  seq=hits(tr,tree(*ob[lab]));e.append(len(seq))
  if len(seq):print('sock',lab,f,p[t[seq[:2,0]]].mean(1),flush=True)
 pp=coords(skin,dg)
 a,b,c,d=[ob[t0] for t0 in key[1:5]]
 socks.append(np.vstack([a[0],b[0],c[0],d[0]]))
 socktri=np.vstack([a[1],b[1]+len(a[0]),c[1]+len(a[0])+len(b[0]),d[1]+len(a[0])+len(b[0])+len(c[0])])
 cache.append(pp)
 log.append(e)
 if any(e) or f%20==0:print(f,e,flush=True)
np.savez(Path(__file__).resolve().parents[1]/'Temp'/('knee'+sys.argv[-1]+'.npz'),log=log,socks=socks,st=socktri,v=np.asarray(cache),frames=np.array(fs))

