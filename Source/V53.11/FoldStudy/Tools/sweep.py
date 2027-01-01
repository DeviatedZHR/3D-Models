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
for start in (0,55,90,110,126,138,150,170,190):
 for strength in (.2,.32,.45):
  for cut in (0,1,2):
   def deform(p):
    x,y,z=p.T;a=abs(x)
    scale=50
    dx=-np.sign(x)*strength*(np.maximum(a-start,0.)+np.clip(scale-abs(a-start),0,scale)**2/(4*scale))
    later=s(y,-105,-235)
    dx=dx*(1-later)-.20*x*later
    if cut==1:dx*=s(y,100,-120)
    if cut==2:dx*=s(y,83,35)
    dy=np.maximum(-y-145,0)*.08
    dz=dy*.45+later*(2+10*s(a,40,100))*s(a,190,140)
    gate=s(z,158,70)
    return np.column_stack([dx,dy,dz])*gate[:,None]
   r=judge(deform)
   print('set',start,strength,cut,sum(r),r,flush=True)
