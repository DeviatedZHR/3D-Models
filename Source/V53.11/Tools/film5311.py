from pathlib import Path
import sys,json,os
import numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
import vis538 as v
os.environ['NUMBA_CACHE_DIR']=str(R/'Temp/numba')
v.O=v.ra.R=R/'Review'
def render(n):
 ex=None
 if n=='Y3' and (R/'Temp/Y3_extra.npz').exists():
  w=np.load(R/'Temp/Y3_extra.npz')
  ex=w['p'],w['f']
 def get(i):
  p,t=v.worn_frame(jobs[i],F,cs,i)
  if ex is not None:p,t=np.vstack((p,ex[0][i])),np.vstack((t,len(p)+ex[1][i])).astype('i')
  return p,t
 if n in ('D','X'):
  d=np.load(R.parent/'V53.10/Temp'/('pose'+n+'.npz'));frames=d['frames'];jobs=d['v'];js=d['joints'];cols=d['colors'];F=d['f'];cs=None
  assert np.array_equal(frames,np.arange(172))
 else:
  v.U=R/'Temp'
  cs=v.read_coat(n);jobs,F,grey,cols,gray,js,_=v.load_subject(n,'ms',False,cs)
  if ex is not None:cols=np.vstack((cols,np.tile([25,37,95],(ex[0].shape[1],1)))).astype('f')
  frames=range(172)
  for a in range(0,360,45):
   v.ra.save(v.draw(jobs[0],grey,a,v.SAMPLER['g'],gray),n+'-g'+str(a),95)
   p,t=get(171)
   v.ra.save(v.draw(p,t,a,v.SAMPLER['c']),n+'-c'+str(a),94)
  for f in [0,13,37,85,130,140,150,160,163]:
   v.ra.save(v.draw(jobs[f],grey,35,(2020,612,888,(0,-26,918)),gray),n+'-b'+str(f),94)
 proj=[]
 for i,f in enumerate(frames):
  p,t=get(i)
  a=35.;cam=(2050,448,663,(0,-24,930))
  size,w,h,ctr=cam;tr=np.deg2rad(a);co,si=np.cos(tr),np.sin(tr)
  pts=(js[i]-np.asarray(ctr))@np.array([[co,si,0],[0,0,-1],[si,-co,0]]).T
  pts[:,:2]=pts[:,:2]*(h/size)+[w/2,h/2]
  proj.append(pts.round(3).tolist())
  if 144<=f<=170:
   v.ra.save(v.draw(p,t,90,(944,694,518,(0,-26,651)),cols),n+'-k'+str(f),94)
   if n not in 'DX':
    v.ra.save(v.draw(jobs[i],grey,83,(941,694,518,(0,-26,651)),gray),n+'-h'+str(f),94)
  if n in ('D','X'):
   import shutil
   for kind in ['m','s']:
    q=R.parent/'V53.10/Review'/(n+'-'+kind+str(f)+'.webp')
    if q.exists():shutil.copyfile(q,R/'Review'/q.name)
   continue
  v.ra.save(v.draw(p,t,a,cam,cols),n+'-m'+str(f),90)
  if f in [0,1,13,25,37,85,120,130,140,150,160,163,171]:v.bones(p,t,a,(2050,602,870,ctr),js[i],None,True,False,n,int(f))
  if f%40==0:print(n,f,flush=True)
 (R/'Temp'/('j'+n+'.json')).write_text(json.dumps(proj,separators=(',',':')))
 print(n,'done',flush=True)
for n in sys.argv[1:]:render(n)
