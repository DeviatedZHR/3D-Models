from pathlib import Path
import sys,json,os
import numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent.parent/'V53.8/Tools'))
import vis538 as v
os.environ['NUMBA_CACHE_DIR']=str(R/'Temp/numba')
v.O=v.ra.R=R/'Review'
def render(n):
 ex=None
 if n.startswith('Y'):
  w=np.load((R.parent if n=='Y3' else R)/'Temp'/(n+'_extra.npz'))
  ex=w['p'],w['f']
 def get(i):
  p,t=v.worn_frame(jobs[i],F,cs,i)
  if ex is not None:p,t=np.vstack((p,ex[0][i])),np.vstack((t,len(p)+ex[1][i])).astype('i')
  return p,t

 v.U=(R.parent if n=='Y3'else R)/'Temp'
 cs=v.read_coat(n);jobs,F,grey,cols,gray,js,_=v.load_subject(n,'ms',False,cs)
 if ex is not None:cols=np.vstack((cols,np.tile([25,37,95],(ex[0].shape[1],1)))).astype('f')
 for f in [171,150,160]:
  p,t=get(f);center=js[f,[10,19]].mean(0)
  cam=(837,704,622,np.array([0,35,935])if f==171 else center+[0,-24,49])
  for a,lab,b,c in [(90,'outer',p,t),(90,'inner',jobs[f],grey)]:
   v.ra.save(v.draw(b,c,a,cam),n+'-'+lab+str(f),97)
  if f==171:
   for angle in range(0,360,45):
    for part,P,F0,rgb in [('wear',p,t,cols),('gray',jobs[f],grey,gray)]:
     v.ra.save(v.draw(P,F0,angle,(1820,476,729,np.array([0,-16,842])),rgb),n+'-'+part+str(angle),94)
 if n=='Y3' and (R/'Review/Y3-k160.webp').exists():return
 for f in range(144,171):
  p,t=get(f)
  hip=js[f,[10,19]].mean(0)
  cam=(917,728,560,hip+[0,-33,49])
  for a,lab,b,c,ct in [(90,'k',p,t,cols),(84,'h',jobs[f],grey,gray),(135,'r',p,t,cols)]:
   v.ra.save(v.draw(b,c,a,cam,ct),n+'-'+lab+str(f),94)
 print(n,'done',flush=True)
for n in sys.argv[1:]:render(n)
