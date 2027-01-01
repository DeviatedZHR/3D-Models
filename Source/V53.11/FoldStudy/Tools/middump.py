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
for i in range(172):
 activate(sc,i);dg=C.evaluated_depsgraph_get()
 angle=min(src.pose.bones[side+'足D'].matrix.to_quaternion().rotation_difference(src.pose.bones['下半身'].matrix.to_quaternion()).angle for side in ['左','右'])
 angle0=ob.evaluated_get(dg).modifiers[-1].node_group.nodes.get('Value').outputs[0].default_value
 print('theta',i,round(angle,3),round(angle0,3),flush=True)
 scale=tension.s(angle0,.23,.785)*tension.s(angle0,1.316,.785)
 if i not in [0,171] and scale<.0001:continue
 p=[];tt=[];ix=[0]
 for n in names:
  v,t=indexed(oo[n],dg)[:2] if n in tension.labels else geom(oo[n],dg)
  if n=='0972':t=t[(v[t,2].min(1)<900)&(v[t,2].max(1)>420)]
  p.append(v);tt.append(t+ix[-1]);ix.append(ix[-1]+len(v))
  d[str(i)+'t'+n]=tt[-1]
 d[str(i)+'p']=np.vstack(p)
 d[str(i)+'a']=scale
 if i==150:indices=ix
 print(i,ix,flush=True)
np.savez(cacheF/'middle.npz',ix=indices,names=names,**d)
