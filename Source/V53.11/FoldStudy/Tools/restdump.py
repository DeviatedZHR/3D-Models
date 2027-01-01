from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foldbase import *
import tension
sc,oo,src=trialF('Y5',True)
names=tension.labels+['0973','0972','0958','0937']
ob=oo['Dress']
att=np.empty((len(ob.data.vertices),3),'f');ob.data.attributes['direction5311'].data.foreach_get('vector',att.ravel())
d={}
for i in [0,171,*range(140,171)]:
 activate(sc,i);dg=C.evaluated_depsgraph_get()
 v0=indexed(ob,dg)[0];ob.modifiers[-1].show_viewport=False;C.view_layer.update()
 v1=indexed(ob,dg)[0]
 ob.modifiers[-1].show_viewport=True;C.view_layer.update()
 scale=np.sum((v0-v1)*att)/np.sum(att*att)*.001
 print(i,scale,np.max(abs(v0-v1-att*1000*scale)),flush=True)
 if i not in [0,171] and scale<.0001:continue
 p=[];tt=[];ix=[0]
 for n in names:
  v,t=indexed(oo[n],dg)[:2] if n in tension.labels else geom(oo[n],dg)
  if n=='0972':t=t[(v[t,2].min(1)<900)&(v[t,2].max(1)>420)]
  p.append(v);tt.append(t+ix[-1]);ix.append(ix[-1]+len(v))
  d[str(i)+'t'+n]=tt[-1]
 d[str(i)+'p']=np.vstack(p)
 d[str(i)+'a']=scale
 if i==160:indices=ix
 print(i,ix,flush=True)
np.savez(cacheF/'solve.npz',ix=indices,names=names,**d)
