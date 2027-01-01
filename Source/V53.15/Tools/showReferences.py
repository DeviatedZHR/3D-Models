"""D/X same-angle upper-garment tracking, rendered directly from 172 PMX cache frames."""
from showFilm import np,v,sys,project,R,T,time,json
def render(n):
 assert n in ('D','X')
 data=np.load(R.parent/'V53.10/Temp'/('pose'+n+'.npz'))
 t0=time.monotonic()
 assert np.array_equal(data['frames'],np.arange(172))
 poses=data['v'];joints=data['joints'];t=data['f'];colors=data['colors']
 out=[];main=[]
 for f,js in enumerate(joints):
  ctr=js[2]*.9+js[3]*.1
  cam=(535,585,535,ctr)
  name=f'show{n}-j{f}'
  if 'overwrite' in sys.argv or not (R/'Review'/(name+'.webp')).is_file():
   v.ra.save(v.draw(poses[f],t,36.,cam,colors),name,89)
  out.append(project(js,36.,cam))
  main.append(project(js,35.,(2050,448,663,(0,-24,930))))
  if f%50==0:print(n,f,round(time.monotonic()-t0,1),flush=True)
 old=json.loads((R.parent/'V53.12/Temp'/f'showJ{n}.json').read_text())
 err=np.max(np.abs(np.asarray(old)-main))
 print(n,'D/X calibration in pixels',err,flush=True)
 assert err<.005
 (T/f'showJacket{n}.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
 for n in sys.argv[1:]:
  if n in ('D','X'):render(n)
