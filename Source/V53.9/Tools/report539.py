from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import seam539,pose539
s,oo,src=begin(p9,'W2')
def report():
 sc1=next(x for x in B.scenes if x.get('trial')=='W1')
 res={'sha':hashlib.sha256(p9.read_bytes()).hexdigest()}
 for f in [171,37,130]:
  pair={}
  for sc in [sc1,s]:
   activate(sc,f);d=C.evaluated_depsgraph_get();ob=ids(sc)
   q={n:geom(ob[n],d) for n in ['0972','Dress','0940']}
   pair[sc['trial']]=(q,indexed(ob['0940'],d)[0])
  stats={}
  for key,ref in [('Dress','0972'),('0940','Dress')]:
   pos=pair['W1'][0][key][0] if key=='Dress' else pair['W1'][1]
   # Only use rest stance masks for the same point sets
   if f==171:
    if key=='Dress':np.save(U9/'idx_Dress.npy',pos)
    else:np.save(U9/'idx_0940.npy',pos)
   x,y,z=np.load(U9/('idx_'+key+'.npy')).T;x=abs(x)
   masks={'front':(x<97)&(y<-73)&(z>1150)&(z<1320),'arch':(x>=45)&(x<=90)&(y<-95)&(z>1210)&(z<1290),'side':(x>=97)&(x<=140)&(y<-10)&(z>1130)&(z<1310),'back':(x<107)&(y>0)&(z>1130)&(z<1345),'neck':(x<64)&(y<-36)&(z>1320)&(z<1400)}
   for tag,(q,coat) in pair.items():
    v=q[key][0] if key=='Dress' else coat
    tr=tree(*q[ref]);ds=np.array([tr.find_nearest(a)[3]for a in v])
    stats[key+tag]={k:[int(m.sum()),*np.percentile(ds[m],[0,50,90,100]).round(3).tolist()]for k,m in masks.items() if m.any()}
  res[str(f)]=stats
 (A9/'pair539.json').write_text(json.dumps(res,indent=1))
 print(res['171'])
report()
pose539.inspect(s,oo,src,A9/'bones539.json')

