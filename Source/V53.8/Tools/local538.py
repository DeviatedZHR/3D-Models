import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
from master538 import update
s,oo,src=begin();update(s,oo,src)
H=np.load(T7/'K2_coat.npz');p=H['p'][0];e=k.edges(H['f'][0]);x,y,z=p[e].mean(1).T
e=e[(k.lens(p[e[:,0]]-p[e[:,1]])>2)&(z>1150)&(z<1330)&(abs(x)<138)&(y<-75)]
for i in (0,13,37,85,120,124,130,135,140,145,150,157,160):
 activate(s,i);v=indexed(oo['0940'],C.evaluated_depsgraph_get())[0]
 _,_,lg=chk(s,oo,i)
 if lg:print("issue",i,lg,flush=True)
 l=k.lens(v[e[:,0]]-v[e[:,1]])
 if i==0:l0=l
 r=l/l0;print('stretch',i, np.percentile(r,[99,100]).round(3),[(e[t].tolist(),round(float(r[t]),2))for t in r.argsort()[-3:]],flush=True)
