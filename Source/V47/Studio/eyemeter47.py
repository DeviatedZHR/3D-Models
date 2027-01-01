"""F1 evaluated geometry, mm, Blender world coordinates. Requires NumPy and Numba."""
from pathlib import Path
import numpy as np, json, hashlib, os
from numba import njit
p=Path(__file__).resolve().parent
objects=['10','12','422','423']
def arc(v,f):
 ids=np.unique(f[f[:,3]==1,:3])
 r=v[ids].astype('f8')*1e3
 r[:,0]=np.abs(r[:,0])
 l=r[r[:,0].argmin()]
 h=r[r[:,0].argmax()]
 dx,dz=h[0]-l[0],h[2]-l[2]
 height=r[:,2]-(l[2]+dz*(r[:,0]-l[0])/dx)
 mid=np.abs(r[:,0]-(h[0]+l[0])*.5)<=.95
 return dict(sag_mm=float(height[mid].mean()),n=int(mid.sum()),inner=l.tolist(),outer=h.tolist(),apex=r[np.argmax(r[:,2])].tolist())
@njit
def depth(zbuf,tags,iris,v,f,side,lash):
 H,W=zbuf.shape
 for q in range(f.shape[0]):
  ia,ib,ic=f[q,0],f[q,1],f[q,2]
  ax=(side*v[ia,0]*1e3-16)*8;ay=(v[ia,2]*1e3-1486)*8
  bx=(side*v[ib,0]*1e3-16)*8;by=(v[ib,2]*1e3-1486)*8
  cx=(side*v[ic,0]*1e3-16)*8;cy=(v[ic,2]*1e3-1486)*8
  sx=max(0,int(np.ceil(min(ax,bx,cx))))
  ex=min(W,1+int(np.floor(max(ax,bx,cx))))
  if sx>=ex:continue
  sy=max(0,int(np.ceil(min(ay,by,cy))))
  ey=min(H,1+int(np.floor(max(ay,by,cy))))
  if sy>=ey:continue
  det=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
  if abs(det)<1e-10:continue
  mat=f[q,3]+100*lash
  for gy in range(sy,ey):
   for gx in range(sx,ex):
    u=((gx-ax)*(cy-ay)-(gy-ay)*(cx-ax))/det
    if u<0:continue
    w=((gy-ay)*(bx-ax)-(gx-ax)*(by-ay))/det
    if w<0 or u+w>1:continue
    y=(1-u-w)*v[ia,1]+u*v[ib,1]+w*v[ic,1]
    if mat==1:iris[gy,gx]=1
    if y<zbuf[gy,gx]:zbuf[gy,gx]=y;tags[gy,gx]=mat
def eye(d,side,state):
 j='422' if side<0 else '423'
 v=d[j+'_'+state];f=d[j+'faces']
 feat=arc(v,f)
 zbuf=np.full((376,460),1000.,'f8');tags=np.full(zbuf.shape,-1,'i');iris=np.zeros(zbuf.shape,'u1')
 depth(zbuf,tags,iris,d['10_'+state],d['10faces'],side,0)
 depth(zbuf,tags,iris,v,f,side,1)
 count=np.count_nonzero(iris)
 ix=int(round((39.44-16)*8))
 irisVis=100*(tags==1).sum()/max(1,count)
 center=(tags[:,ix-3:ix+4]==1)|(tags[:,ix-3:ix+4]==6)
 feat.update(iris_pct=float(irisVis),aperture_mm=float(center.sum()/7/8),exposed_samples=int(np.count_nonzero(tags==1)),iris_samples=int(count))
 return feat
def main():
 m={}
 for n in ['V34','47master','47game']:
  with np.load(p/(n+'_samples.npz')) as f:d={k:f[k]for k in f}
  z=json.loads((p/(n+'_check.json')).read_text('utf8'))
  states=['base'] if n=='V34' else ['base']+[str(i) for i in range(9)]+['open','smile','happy','side','down','sky']
  z['L']={st:eye(d,1,st) for st in states}
  z['R']={st:eye(d,-1,st) for st in states}
  if n!='V34':
   z['reopen_max_mm']={i:float(np.linalg.norm(d[i+'_base']-d[i+'_open'],axis=1).max()*1e3) for i in objects}
  m[n]=z
  print(n,*[(st,*[round(z['L'][st][k],3)for k in ['sag_mm','iris_pct','aperture_mm']])for st in states if st in ['base','4','8','smile','happy']])
 a=np.load(p/'V34_samples.npz');b=np.load(p/'47master_samples.npz')
 g0=json.loads((p/'Fit-reference.json').read_text('utf8'));g=np.load(p/'47game_samples.npz')
 m['master_neutral_max_mm']={i:float(np.linalg.norm(a[i+'_base']-b[i+'_base'],axis=1).max()*1e3)for i in objects}
 assert set(g0)=={k for k in g.files if k.startswith('Fit')}
 assert all(hashlib.sha256(g[k].tobytes()).hexdigest()==h for k,h in g0.items())
 m['Fit_delta_max_mm']={k:0.0 for k in g0}
 print('Fit',max(m['Fit_delta_max_mm'].values()))
 for n in ['47master','47game']:
  for side in 'LR':
   z=m[n][side]
   assert abs(z['smile']['sag_mm']-z['base']['sag_mm'])<.001
   assert abs(z['base']['sag_mm']-m['V34'][side]['base']['sag_mm'])<(.001 if n=='47master' else .125)
   assert z['8']['iris_pct']<.01
   assert all(z[str(i)]['iris_pct']>=z[str(i+1)]['iris_pct'] for i in range(8))
  assert m[n]['default']==0. and m[n]['controls']['lidRest']==0.
  assert max(m[n]['reopen_max_mm'].values())<.001
 assert m['47master']['arc']==1. and m['47master']['blink']==0.
 assert max(m['master_neutral_max_mm'].values())<.001
 assert max(m['Fit_delta_max_mm'].values())<.001
 (p/'measurement47.json').write_text(json.dumps(m,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()




