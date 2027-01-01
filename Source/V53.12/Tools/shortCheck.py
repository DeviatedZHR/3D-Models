from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[2]/'V53.11/FoldStudy/Tools')]
from foldbase import *
import shorts
study=Path(__file__).resolve().parents[1]
sc,o,src=trialF('Y5');shorts.apply(sc,o,src)
p=study/'Temp';vstack=[];rows=[]
for frame in [*range(172),*[i/8 for i in range(130*8,171*8)if i%8]]:
 sc.frame_set(int(frame),subframe=float(frame%1));dg=C.evaluated_depsgraph_get()
 v,t=geom(o['0973'],dg);tr=tree(v,t)
 if not frame:E=k.edges(t)
 L=np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1)
 if not frame:ref=L
 flags=[len(selfcheck(tr,t))]+[len(hits(tr,tree(*geom(o[n],dg))))for n in ['0972','Dress','0940']]
 if sum(flags):print('issue',frame,flags,flush=True)
 rows.append([frame,*flags,*np.percentile(L/ref,[50,95,99,100]).tolist()])
 if frame%1==0:
  vstack.append(v)
  if frame==171:np.save(p/'shorts.npy',np.array(vstack))
 if len(rows)%50==0:print('pass',len(rows),rows[-1],flush=True)
import json
(study/'Audit/shorts.json').write_text(json.dumps(rows))
print('summary',len(rows),np.max(rows,axis=0),flush=True)

