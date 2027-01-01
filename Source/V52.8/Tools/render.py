from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import shutil
stamp=args[0]
if stamp:
 load(dst if stamp=='final'else D/'Temp'/(stamp+'.blend'))
 keys={s['trial']:s for s in B.scenes}
 for task in args:
  if ':'not in task:continue
  ks,vs=task.split(':')
  for k in ks.split(','):
    for v in vs.split(','):render(keys[k],k,v,'draft'in args)
 if 'all'in args:
  for p in 'RBAU':
   for h in ['D2','C2','C1','C3','D1','D3']:
    if h=='P2' and p!='B':continue
    k=p+h
    if k not in keys:continue
    for a in (['detail','r90','match','front','l45','r45','tilt','l90','0','35','90'] if p=='R' else ['front','0','35']):render(keys[k],k,a)

