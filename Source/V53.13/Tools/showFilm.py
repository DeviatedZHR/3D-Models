"""Generate disjoint Z1 / A1 calibrated motion and eight-angle caches. All distances in mm."""
from pathlib import Path
import sys,json,os,time
import numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
import vis538 as v
os.environ['NUMBA_CACHE_DIR']=str(R/'Temp/showNumba')
v.O=v.ra.R=R/'Review'
H=R.parent/'V53.12/Temp'
T=R/'Temp';REF=R.parent/'V53.10'
k=v.k
DA=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
DRAW=~np.isin(k.fl,['0972','0973','0940','0012'])
tf=k.T+v.PC
bf=tf[(k.body()[k.T,2]>105).all(1)]
sf=np.load(k.U/'shorts.npz')['f']+v.SC
def render(n):
 start=time.monotonic()
 def get(i):
  if n in ('D','X'):return jobs[i],F
  tri=DA[i]if 0<i<171 else k.F
  assert np.array_equal(k.lab[tri[:,0]],k.fl)
  p,t=v.worn_frame(jobs[i],np.vstack([tri[DRAW],bf,sf]).astype('i'),cs,i)
  return np.vstack((p,ex[0][i])),np.vstack((t,len(p)+ex[1][i])).astype('i')
 if n in ('D','X'):
  d=np.load(REF/'Temp'/('pose'+n+'.npz'));frames=d['frames'];jobs=d['v'];js=d['joints'];cols=d['colors'];F=d['f'];cs=None
  assert np.array_equal(frames,np.arange(172))
 else:
  v.U=H if n=='Z1'else T
  cs=v.read_coat(n);jobs,F,grey,cols,gray,js,_=v.load_subject(n,'ms',False,cs)
  with np.load(v.U/(n+'_extra.npz'))as w:
   ex=w['p'],w['f']
   palette=np.tile([25,37,95],(ex[0].shape[1],1)).astype('f')
   if n=='A1':
    ws,wc=int(w['waist_start']),int(w['waist_count'])
    assert wc>0 and ws+wc==len(palette)
    palette[ws:ws+wc]=[192,200,218]
    if 'binding_start' in w.files and 'binding_count' in w.files:
     bs,bc=int(w['binding_start']),int(w['binding_count'])
    else:
     with np.load(H/'Z1_extra.npz')as old:bs=old['p'].shape[1]
     bc=ws-bs
    assert 0<bs<ws and bs+bc==ws
    palette[bs:bs+bc]=cols[int(np.flatnonzero(k.lab=='Dress')[0])]
    print('binding',bs,bc,'waist',ws,wc,flush=True)
  cols=np.vstack((cols,palette)).astype('f')
  frames=range(172)
  b=np.load(v.U/(n+'_bones.npz'))
  assert b['heads'].shape[0]==172
  for a in range(0,360,45):
   for state in ['g','c','w']:
    target=f'show{n}-{state}{a}'
    if (v.O/(target+'.webp')).exists() and 'overwrite'not in sys.argv:continue
    p,t=get(171)
    if state=='g':p,t=jobs[171],grey
    v.ra.save(v.draw(p,t,a,(1820,518,790,(0,-10,845)),gray if state=='g'else cols if state=='w'else None),target,92)
 def project(i,ang,cam):
  size,w,h,ctr=cam;co,si=np.cos(np.deg2rad(ang)),np.sin(np.deg2rad(ang))
  pts=(js[i]-np.asarray(ctr))@np.array([[co,si,0],[0,0,-1],[si,-co,0]]).T
  pts[:,:2]=pts[:,:2]*(h/size)+[w/2,h/2]
  return pts.round(3).tolist()
 proj=[];angle=35.;cam=(2050,448,663,(0,-24,930))
 for i,f in enumerate(frames):
  proj.append(project(i,angle,cam))
  target='show'+n+'-m'+str(i)
  if n in ('D','X') and (REF/'Review'/(n+'-m'+str(i)+'.webp')).exists():continue
  if (v.O/(target+'.webp')).exists() and 'overwrite' not in sys.argv:continue
  p,t=get(i)
  v.ra.save(v.draw(p,t,angle,cam,cols),target,89)
  if i%40==0:print(n,f,round(time.monotonic()-start,1),flush=True)
 (T/('showJ'+n+'.json')).write_text(json.dumps(proj,separators=(',',':')))
 print(n,'done',round(time.monotonic()-start,1),flush=True)
for n in sys.argv[1:]:
 if n in ('D','X','Z1','A1'):render(n)
