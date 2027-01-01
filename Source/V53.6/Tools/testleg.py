import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
sc=next(a for a in B.scenes if a.get('trial')=='U1');activate(sc,0);oo=ids(sc)
for f in [0,160,171]:
 activate(sc,f);dg=C.evaluated_depsgraph_get();g=tree(*geom(oo['0972'],dg))
 for n in 'Dress 0940 0937 0938 0939 0943 0959 0960 0961 0963 0973 0965 0966'.split():
  p,t=geom(oo[n],dg);h=hits(g,tree(p,t))
  if len(h):
   idx=np.unique(t[h[:,1]]);print(n,f,len(h),idx[:35],p[idx].min(0).round(),p[idx].max(0).round())
   if n in ('0959','0960'):print('base',k.v[k.lab==n][idx].min(0).round(),k.v[k.lab==n][idx].max(0).round())
