from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
from hit535 import tree,selfcheck
bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='U1')
oo=ids(sc);activate(sc,0)
o=oo['0937']

import finish937
m=finish937.apply(oo)
rows=[]
for f in range(172):
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 p,t=geom(o,dg);g=tree(p,t);h=selfcheck(g,t)
 a,b=geom(oo['0943'],dg);se=tree(a,b);h2=selfcheck(se,b)
 x,y=geom(oo['0972'],dg);skin=tree(x,y)
 dx,dy=geom(oo['Dress'],dg);dress=tree(dx,dy)
 v,_,_=indexed(o,dg)
 vec=k.unit(v[631]-v[629]);z=v[624]-v[629];z=k.unit(z-np.dot(z,vec)*vec)
 r=(v[[630,637]]-v[629])@z
 rows.append([len(h),len(h2),len(g.overlap(skin)),len(se.overlap(skin)),len(g.overlap(dress)),len(p),*r])
 if (sum(rows[-1][:5]) or f%32==0):print(f,rows[-1],flush=True)
print('results',np.sum(rows,0),np.min(rows,0),np.max(rows,0),flush=True)
