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
for start in (50,80,105,130,145):
 for strength in (.3,.43,.55):
  for end in (0,25,-30,-60):
   def deform(p):
    x,y,z=p.T;a=abs(x)
    later=s(y,-105,-235)
    dx=-np.sign(x)*strength*np.maximum(a-start,0.)
    dx=(dx*(1-later)-.20*x*later)*s(y,end,-180)
    dy=np.maximum(-y-145,0)*.08
    dz=dy*.45+later*(2+10*s(a,40,100))*s(a,190,140)
    return np.column_stack([dx,dy,dz])*s(z,158,70)[:,None]
   r=judge(deform)
   print('set',start,strength,end,sum(r),r,flush=True)
