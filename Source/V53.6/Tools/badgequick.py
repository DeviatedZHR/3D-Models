import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

import badge536,json
from hit535 import tree,hits
badge536.apply(oo);import badgefix536;badgefix536.apply(oo)
out={};targets={'0000':['0938'],'0954':['0939'],'0958':['0939','0937','0940']}
for fr in [0,171,37,*range(112,134)]:
 activate(sc,fr);dg=C.evaluated_depsgraph_get()
 st={}
 for n,xs in targets.items():
  p,f=geom(oo[n],dg);g=tree(p,f)
  for x in xs:
   if x not in st:st[x]=tree(*geom(oo[x],dg))
   h=st[x];vals=np.array([h.find_nearest(pt)[3]for pt in p])
   out.setdefault(n+'_'+x,[]).append([float(vals.min()),float(np.median(vals)),float(vals.max()),len(hits(g,h))])
 if fr%30==0:print(fr,flush=True)
for n,v in out.items():
 d=np.array(v)
 print(n,d.min(0),d.max(0),np.argmax(d[:,-1]),(d[:,-1]>0).sum(),flush=True)
(U6.parent/'Audit/badgefix536.json').write_text(json.dumps(dict(entries=out,notes='Entries by frame F000–171, each row [minimum trim-vertex distance mm, median mm, maximum mm, triangle pairs intersecting]. 0958 is a curved metal hook having multiple anchor panels. Some intentional seat penetrations are possible.'),indent=1),encoding='utf8')
