from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import shutil
stamp=args[0]
if stamp=='control':
 for p in 'RAU':
  for h in ['H0','H21']:
   for v in views(p+h):
    if v=='match':continue
    name=p+h+'-'+v+'.webp'
    orig=src.parents[1]/'Review'/name
    dest=D/'Review'/name
    if not dest.exists():shutil.copyfile(orig,dest)
    assert sha(orig)==sha(dest)
 load(src)
 for s in B.scenes:
  if s['trial'] in ('RH0','RH21'):render(s,s['trial'],'match')
else:
 load(dst if stamp=='final'else D/'Temp'/(stamp+'.blend'))
 keys={s['trial']:s for s in B.scenes}
 for task in args:
  if ':'not in task:continue
  ks,vs=task.split(':')
  for k in ks.split(','):
   for v in vs.split(','):render(keys[k],k,v,'draft'in args)
 if 'all'in args:
  for p in 'RAU':
   for h in ['K1','K2','K3','P1','P2','P3','H0','H21']:
    k=p+h
    if k not in keys:continue
    if 'konly'in args and h[0]!='K':continue
    if 'ponly'in args and h[0]!='P':continue
    for a in (['match','front','detail','side','r90','r45','l45','tilt','l90','0','35','-35','90','180'] if p=='R' else views(k)):render(keys[k],k,a)

