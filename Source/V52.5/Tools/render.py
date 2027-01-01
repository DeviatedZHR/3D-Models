from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
stamp=args[0] if args else 'final'
if stamp=='old':
 load(src);plan={k+'H0':next(sc for sc in B.scenes if sc['trial']==k+'G2') for k in 'RA'}
else:
 load(dst if stamp=='final' else D/'Temp'/(stamp+'.blend'));plan={sc['trial']:sc for sc in B.scenes}
for k,sc in plan.items():
 if 'control'in args and k.endswith('21'):continue
 if 'new'in args and not k.endswith('21'):continue
 if 'all' in args:
  for a in views(k):render(sc,k,a)
 for task in args:
  if ':' not in task:continue
  keys,angles=task.split(':')
  if k in keys.split(','):
   for a in angles.split(','):render(sc,k,a,'draft' in args)
