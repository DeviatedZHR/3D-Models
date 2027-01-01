from pathlib import Path
import sys,json
import numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
import vis538 as v
v.O=v.ra.R=R/'Review'
def render(n):
 if n in 'DX':
  d=np.load(R/'Temp'/('pose'+n+'.npz'));frames=d['frames'];jobs=d['v'];js=d['joints'];cols=d['colors'];F=d['f'];cs=None
 else:
  v.U=R/'Temp' if n=='W2'else R.parent/'V53.8/Temp'
  cs=v.read_coat(n);jobs,F,_,cols,_,js,_=v.load_subject(n,'ms',False,cs)
  frames=range(172)
 for i,f in enumerate(frames):
  if not 149<=f<=170 and not (n.startswith('W')and 13<=f<=60):continue
  p,t=v.worn_frame(jobs[i],F,cs,i)
  if f<149:
   v.ra.save(v.draw(p,t,39,(785,616,514,(0,-59,1280)),cols),n+'-a'+str(f),92)
  else:
   cam=(1890,458,746,(0,-23,870))
   v.ra.save(v.draw(p,t,35,cam,cols),n+'-m'+str(f),92)
   v.bones(p,t,35,cam,js[i],None,True,False,n,int(f))
 print(n,flush=True)
for n in ['W2','W1','X','D']:render(n)

