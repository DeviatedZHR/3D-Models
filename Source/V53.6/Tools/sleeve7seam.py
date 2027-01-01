from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
home=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(home/'Tools'),str(home.parent/'V53.5/Tools')]
from build535 import *
from hit535 import tree,selfcheck
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:]
from base536 import start,modify
sc,t1,obs=start();modify(sc,obs,extra=False)
ns=['0937','0938','0939']

import sleeve536b as sl
sl.apply(obs);k1=obs["0943"].data.shape_keys.key_blocks[-1]
for n in ns:
 for m in obs[n].modifiers:
  if m.type=='WELD':m.show_viewport=False
regions=[('0937',495,64),('0939',808,174)]
all_data=[]
for f in (0,30,37,81,117,120,130,135,140,148,150,160,162,163,171):
 activate(sc,f)
 samples=[]
 for a in [0.,1.]:
  k1.value=a;C.view_layer.update();dg=C.evaluated_depsgraph_get()
  samples.append({n:coords(obs[n],dg)for n in ['0937','0939','0943']})
 detail=[]
 for n,i,j in regions:
  dist=[float(np.linalg.norm(p[n][i]-p['0943'][j])) for p in samples]
  dp=samples[1][n][i]-samples[0][n][i];dq=samples[1]['0943'][j]-samples[0]['0943'][j]
  detail.append([*dist,float(np.linalg.norm(dp-dq))])
 all_data.append(detail)
rows=np.array(all_data)
print('seams',rows.max(0),np.abs(rows[:,:,0]-rows[:,:,1]).max(0),flush=True)
(home/'Audit/sleeves536seams.json').write_text(json.dumps({'frames':[0,30,37,81,117,120,130,135,140,148,150,160,162,163,171],'sample_names':regions,'fields':['before seam key distance mm','after seam key distance mm','delta vector norm mm'],'values':all_data}),'utf8')
