import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foldbase import *
import hip,rear,tension,measure
from tension import s
sc,o,src=sourceF();hip.apply(sc,o,src);rear.apply(sc,o,src)
activate(sc,0);dg=C.evaluated_depsgraph_get()
labs=['Dress','0940']
base={n:geom(o[n],dg)for n in labs}
activate(sc,160);dg=C.evaluated_depsgraph_get()
c=np.array([0.,133.82712,626.496])
obj=parts(o,dg,labs+['0972','0973'])
body=[tree(*obj[n]) for n in ['0972','0973']]
def judge(d):
 trs=[];l=[]
 for n in labs:
  p,f=obj[n];p=p+d(p-c);q=tree(p,f);trs.append(q)
  l+= [len(selfcheck(q,f)),len(hits(q,body[0])),len(hits(q,body[1]))]
 l.append(len(hits(*trs)))
 return l
for strength in (.11,.14,.17,.2,.22,.25):
 for up in (5,12,20):
  for yfactor in (0,.08,.14):
   def deform(p):
    x,y,z=p.T;d=s(y,-95,-215)
    return np.column_stack([-strength*x,yfactor*np.maximum(-y-118,0),d*up-yfactor*.35*np.minimum(y+118,0)])*s(z,205,59)[:,None]
   r=judge(deform)
   print('set',strength,up,yfactor,sum(r),r,flush=True)
