from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
X=np.load(T/(sys.argv[1]+'.npz')); old=np.load(T/'hoodAnim.npz')
for k,a in [('0937','R0937'),('0940','0940'),('0943','H0943')]:
 g=np.load(T/f'cloth_HT{k}.npz');c=np.load(T/f'clothUV_{a}.npz')
 u=c['uv'] if k!='0940' else np.load(T/f'clothFlow_{k}.npz')['attribute'][:,:2]
 f=g['idx'];li=g['li']
 if k=='0943':f=f[f.min(1)>=431]
 p=X[k];b=li[f]
 if len(p)<172:continue
 print(k,'F171 VERIFY', np.linalg.norm(g['p']-p[171],axis=-1).max())
 target=u[f]*float(c['res'])/float(c['ppm'])
 du=np.linalg.norm(target-np.roll(target,1,1),axis=2)
 dp=np.linalg.norm(p[:,b]-np.roll(p[:,b],1,2),axis=3)
 r=du[None]/dp
 fail=(r<.5)|(r>2.)
 print(k,r.min(),r.max(),fail.sum(),r[171].min(),r[171].max(),fail[171].sum())
 if k!='0943':
  diff=np.linalg.norm(p-old[k],axis=2).max(0)>.001
  print('edited',diff.sum())
  fail &= diff[b].any(1)[None,:,None]
 zz=np.argwhere(fail)
 print('relevant',len(zz),np.unique(b[zz[:,1]],axis=0)[:20])
 if len(zz):
  print('fail',r[fail].min(),r[fail].max())

