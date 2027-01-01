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
  for p in 'RBAU':
   for h in ['R2','Q2','R1','R3','Q1','Q3','P2']:
    if h=='P2' and p!='B':continue
    k=p+h
    if k not in keys:continue
    for a in (['detail','r90','match','front','l45','r45','tilt','l90','0','35','90'] if p=='R' else ['front','0','35']):render(keys[k],k,a)

