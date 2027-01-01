from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
import numpy as np
arm=next(o for o in s.objects if o.type=='ARMATURE' and len(o.data.bones)==156)
for t in [0,1,3,5,7,10,12,14,18,22,26,29,37,68,*range(73,87),93,99,109,120,130,171]:
 s.frame_set(t)
 k=obj('0937').data.shape_keys.key_blocks
 p=arm.pose.bones
 print(t,round(k['V523_RelaxFit'].value,4),round(k['529 · 左臂保留垂放'].value,4),end=' ')
 for side in 'RL':
  u,e,w=[np.array(p['DEF-'+n+'.'+side].head)*1000 for n in ('UpperArm_1','Forearm_1','Wrist')]
  v=e-u
  print(round(np.degrees(np.arccos(-v[2]/np.linalg.norm(v))),2),round(v[1],1),round(e[2],1),end=' ')
 print()
