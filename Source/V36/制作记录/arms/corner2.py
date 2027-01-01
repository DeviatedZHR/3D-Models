from pathlib import Path
import runpy
v=Path(__file__).resolve().parent
A=runpy.run_path(str(v/'apply.py'))
base_neck=runpy.run_path(str(v.parent/'fit'/'neck.py'))['neck']
step=A['step']
def neck(q):
 x,y,z=q
 a=step(75.,100.,abs(x))
 x=x+9.*a*(1 if x>0 else -1);y=y+25.*a
 t=step(67.,104.,abs(x))*step(-46.,-2.,y)*step(1190.,1240.,z)
 base=base_neck(q)
 if t<=0:return base
 side='L' if x>0 else 'R'
 row=A['shoulder']((x,y,z),side)
 upper='DEF-UpperArm_1.'+side;sh='DEF-Shoulder.'+side
 if upper in row:
  transfer=row[upper]*.55*(1-step(-3.,37.,y))
  row[sh]=row.get(sh,0.)+transfer;row[upper]-=transfer
 return A['unit']({key:row.get(key,0.)*t+base.get(key,0.)*(1-t) for key in sorted(set(row)|set(base))})


