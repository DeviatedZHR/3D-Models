from pathlib import Path
import sys;sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'V52.15/Tools'));sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from core15 import *
rr.load(P);sc=next(i for i in B.scenes if i['trial']=='B3');ob=ids(sc);arm=rigof(sc);activate(sc,0)
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cut16,relieve16 as rel,hits15 as ht,stretch15 as st,relnew
rel.apply(sc,ob);print(relnew.apply(sc,ob),flush=True);cut16.apply(sc,ob,'C3')
base=dict(np.load(D.parent/'V52.16/Temp/C3.npz'));gg,lab,first=st.groups(base,True)
p,q=gg['coatAxilla'].T;p-=first['0940'];q-=first['0940']
activate(sc,1);v=rel.points(rel.mesh(ob['0940']));lens=rel.lengths(v[p]-v[q]);mx=0
ht.parts={k:pair for k,pair in ht.parts.items()if '0940' in pair}
names=set('/'.join(ht.parts.values()).split('/'));G=ht.faces(base,base['f'])
for f in range(1,171):
 activate(sc,f);v=rel.points(rel.mesh(ob['0940']));r=rel.lengths(v[p]-v[q])/lens
 mx=max(mx,float(r.max()))
 if f in range(6,75) or f in range(76,94) or f in range(120,160):
  target=base['v'][0].copy();obj=G.copy()
  for n in names:
   m=rel.mesh(ob[n]);target[G[n][0]]=rel.points(m)
   m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel());obj[n]=G[n][0],t,t.tolist()
  c={k:t for k,t in ht.sample(target,obj).items()if t}
  if c:print('issue',f,c,flush=True)
 if (r>2).any() or f in (35,37,140):print(f,r.max(),list(zip(p[r>2].tolist(),q[r>2].tolist())),flush=True)
print('Done',mx)
