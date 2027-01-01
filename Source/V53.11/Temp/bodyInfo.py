from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/('V53.'+str(n))/'Tools')for n in range(11,4,-1)]
from base5310 import *
R=Path(__file__).resolve().parents[2]
U=R/'V53.11/Temp'
sc,oo,src=begin(p10,'X1')

for lab in ('0972','0973','0959','0965'):
 o=oo[lab]
 print(lab,[(m.name,m.type,m.show_viewport)for m in o.modifiers],[x.name for x in o.data.shape_keys.key_blocks]if o.data.shape_keys else None,o.matrix_world)
for f in [0,13,130,140,146,148,150,152,154,156,158,160,164,171]:
 activate(sc,f)
 print('pose',f)
 for s in ['左','右']:
  a,b,c=[src.pose.bones[t]for t in ['下半身',s+'足D',s+'ひざD']]
  from math import degrees
  print(s,*[round(degrees(u.matrix.to_quaternion().rotation_difference(v.matrix.to_quaternion()).angle),2)for u,v in [(a,b),(b,c)]],*(round(degrees(e),2)for e in b.rotation_quaternion.to_euler()))
