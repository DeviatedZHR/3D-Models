"""V53.14 calibrated actions, diagnostic inner layer and neutral turntables. All positions in mm.
Run python -B Tools/showFilm.py A1 B1 overwrite
"""
from pathlib import Path
import sys,json,os,time
import numpy as np
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.8/Tools'))
import vis538 as v
os.environ['NUMBA_CACHE_DIR']=str(R/'Temp/showNumba')
v.O=v.ra.R=R/'Review'
T=R/'Temp';H=R.parent/'V53.13/Temp'; k=v.k
DA=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
DRAW=~np.isin(k.fl,['0972','0973','0940','0012'])
HEAD=np.isin(k.fl,k.head.split())&DRAW
SKIN= k.T+v.PC
FEET=SKIN[(k.body()[k.T,2]>105).all(1)]
SHORT=np.load(k.U/'shorts.npz')['f']+v.SC
def project(js,angle,cam):
 size,w,h,ctr=cam;co,si=np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))
 pts=(js-np.asarray(ctr))@np.array([[co,si,0],[0,0,-1],[si,-co,0]]).T
 pts[:,:2]=pts[:,:2]*(h/size)+[w/2,h/2]
 return pts.round(3).tolist()
def render(n):
 start=time.monotonic()
 v.U=H if n=='A1' else T
 cs=v.read_coat(n);jobs,F,grey,cols,gray,js,_=v.load_subject(n,'ms',False,cs)
 assert cs is not None
 white=cols[np.flatnonzero(k.lab=='Dress')[0]]
 with np.load(v.U/(n+'_extra.npz')) as w:
  ep,ef=w['p'],w['f']
  ws,wc=int(w['waist_start']),int(w['waist_count'])
  bs,bc=(int(w[k])if k in w else 0 for k in ['binding_start','binding_count'])
  assert wc>0 and ws+wc==ep.shape[1]
  assert (n=='A1' and bs>0 and bc>0 and bs+bc==ws)or(n=='B1' and not bc)
  palette=np.tile([25,37,95],(ep.shape[1],1)).astype('f')
  palette[ws:ws+wc]=[192,200,218]
  if bc:palette[bs:bs+bc]=white
  print('binding',bs,bc,'waist',ws,wc,flush=True)
 cols=np.vstack((cols,palette)).astype('f')
 draw=DRAW.copy()
 if n=='B1':
  with np.load(T/'B1_dress.npz') as w:dv,df=w['p'],w['f']
  assert dv.ndim==3 and dv.shape[0]==172 and np.isfinite(dv).all()
  assert df.ndim in (2,3) and df.shape[-1]==3 and df.max()<dv.shape[1]and df.min()>=0
  draw&=k.fl!='Dress'
  cols=np.vstack((cols,np.tile(white,(dv.shape[1],1)))).astype('f')
 def get(i,inner=False,close=False):
  tri=DA[i] if 0<i<171 else k.F
  assert np.array_equal(k.lab[tri[:,0]],k.fl)
  rr=ef[i][np.any(ef[i],axis=1)]
  ff=cs[1][i];ff=ff[np.any(ff,axis=1)]
  if inner:
   if close:mask=np.zeros_like(draw)
   else:mask=HEAD|np.isin(k.fl,'0959 0960 0961 0962 0963 0964 0965 0966'.split())
   if n=='A1':mask|=k.fl=='Dress'
   ff=ff[:0]
   rr=rr[rr.min(1)>=(bs if bc else ws)]
  else:mask=draw
  p=np.vstack((jobs[i],cs[0][i],ep[i]))
  t=np.vstack([tri[mask],FEET,SHORT,ff+jobs.shape[1],rr+jobs.shape[1]+cs[0].shape[1]])
  if n=='B1':
   fi=df[i] if df.ndim==3 else df
   t=np.vstack((t,fi[np.any(fi,axis=1)]+len(p)))
   p=np.vstack((p,dv[i]))
  assert len(cols)==len(p) and t.max()<len(p) and t.min()>=0
  return p,t.astype('i')
 def needed(n):return not (v.O/(n+'.webp')).is_file() or 'overwrite' in sys.argv
 for a in range(0,360,45):
  for state in ('gicw' if n=='B1' else 'i'):
   target=f'show{n}-{state}{a}'
   if not needed(target):continue
   if state=='g':p,t=jobs[171],grey
   else:p,t=get(171,state=='i')
   v.ra.save(v.draw(p,t,a,(1820,518,790,(0,-10,845)),gray if state=='g'else cols if state!='c'else None),target,92)
 normal=[];inner=[]
 for i in range(172):
  for close in [True,False]:
   if close:
    ctr=js[i,2]*.64+js[i,3]*.36
    cam=(455,585,535,ctr)
    angle=84.
    tgt=f'show{n}-u{i}'
    dest=inner
   else:
    cam=(2050,448,663,(0,-24,930));angle=35.
    tgt=f'show{n}-m{i}'
    dest=normal
   dest.append(project(js[i],angle,cam))
   if (not close and n=='A1') or not needed(tgt) or ('test'in sys.argv and i not in [171,37,130,160]):continue
   p,t=get(i,close,close)
   v.ra.save(v.draw(p,t,angle,cam,cols),tgt,91 if close else 89)
  if i%40==0:print(n,i,round(time.monotonic()-start,1),flush=True)
 if n=='A1':assert normal==json.loads((H/'showJA1.json').read_text())
 for key,proj in [('showJ',normal),('showTorso',inner)]:
  (T/f'{key}{n}.json').write_text(json.dumps(proj,separators=(',',':')))
 print(n,'done',round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
 for n in sys.argv[1:]:
  if n in ('A1','B1'):render(n)
