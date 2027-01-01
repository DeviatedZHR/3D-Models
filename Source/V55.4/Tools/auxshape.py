from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
import numpy as np
def coords(a):
 b=np.empty((len(a.data),3),'f');a.data.foreach_get('co',b.ravel());return b*1000
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 sh=o.data.shape_keys
 if sh and sh.animation_data and sh.animation_data.action:
  for k in sh.key_blocks:
   if '529 ·' in k.name or 'V523_RelaxFit' in k.name:
    x=coords(k)-coords(k.relative_key);length=np.linalg.norm(x,axis=1)
    print(o.name,k.name,k.mute, k.value, np.max(length),np.sum(length>.01),np.sum((coords(k)[:,0]>0)&(length>.01)))
