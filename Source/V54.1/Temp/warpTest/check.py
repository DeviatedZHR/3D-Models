from analyse import *
import json
all={}
for k in K:
 g=np.load(TMP/f'clothFormal_{k}.npz');li=g['li'];tag=str(g['atlas_tag']);f=g['idx']
 c=np.load(TMP/f'clothUV_{tag}.npz')
 f0=np.load(TMP/f'clothFlow_{tag}.npz');a0=f0['attribute'];x=np.load(T/f'{k}.npy')
 factor=float(c['res'])/float(c['ppm'])
 p=g['p'][li[f]];e=p[:,1:]-p[:,0:1]
 norm=lambda v:np.linalg.norm(v,axis=-1)
 n=np.cross(e[:,0],e[:,1]);A=norm(n);n/=A[:,None]
 def tan(u):
  z=u[f,:2].astype('d')
  a=(np.linalg.inv(z[:,1:]-z[:,0:1])@e)[:,0]
  return a/norm(a)[:,None]
 t0,t1=tan(a0),tan(x)
 cc=(t0*t1).sum(1);ss=(n*np.cross(t0,t1)).sum(1)
 ag=np.arctan2(np.bincount(f.ravel(),weights=(A*ss).repeat(3)),np.bincount(f.ravel(),weights=(A*cc).repeat(3)))
 ang=(f0['angle']+ag).astype('f')
 np.savez(T/f'static{k}.npz',attribute=x,angle=ang,orig_angle=f0['angle'],orig_attribute=a0)
 flips=[];res={}
 def seams(a):
  ids=np.unique(a[:,:2],axis=0,return_inverse=True)[1].ravel()
  v=np.stack([li[f],np.roll(li[f],1,1)],2).reshape(-1,2)
  q=np.stack([ids[f],np.roll(ids[f],1,1)],2).reshape(-1,2)
  sort=np.argsort(v,axis=1);v=np.take_along_axis(v,sort,axis=1);q=np.take_along_axis(q,sort,axis=1)
  idx=np.argsort(v[:,0]*len(li)+v[:,1]);v=v[idx];q=q[idx]
  return np.flatnonzero(((v[1:]==v[:-1]).all(1))&((q[1:]!=q[:-1]).any(1)))
 diff=np.setxor1d(seams(a0),seams(x));res['seam_changes']=len(diff)
 for tag,z in [('before',a0),('after',x)]:
  s=z[d[k+'f'],:2].astype('d')*factor
  p=d[k+'p'][np.arange(172)[:,None,None],d[k+'f']].astype('d')
  e=p[:,:,1:]-p[:,:,:1]
  A=norm(np.cross(e[:,:,0],e[:,:,1]))
  dist=norm(s-np.roll(s,1,axis=2))/norm(p-np.roll(p,1,axis=2))
  bad=((dist<.5)|(dist>2)).any(2);pct=100*(A*bad).sum(1)/A.sum(1)
  flips=int((np.linalg.det(s[:,:,1:]-s[:,:,:1])<=0).sum())
  res[tag]=dict(frames=int((pct>0).sum()),peak=pct.max(),peak_frame=int(pct.argmax()),mean=pct.mean(),standing=pct[171],flips=flips)
 print(k,res,flush=True);all[k]=res
(T/'summary.json').write_text(json.dumps(all,indent=1),'utf8')

