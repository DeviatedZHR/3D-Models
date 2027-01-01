from pathlib import Path
import numpy as np,json,hashlib
home=Path(__file__).resolve().parents[1];t=home/'Temp';s=t/'sealed';A=home.parent/'基石少女-V54.1-定档'
j=np.load(t/'B1_bones.npz')['heads'][:,1:6];d=np.load(s/'motion.npz');b=np.load(s/'base.npz')
assert d['hash'].item()==hashlib.sha256(next(A.glob('*.blend')).read_bytes()).hexdigest()
rec={'hash':d['hash'].item(),'characters':{}}
def add(name,v,J,hair):
 # Coordinates are in world mm. Track the same vertices selected at F171. Moving waist reference.
 x,y,z=v[171].T
 mask=(abs(x)<163)&(y>55)&(z>710)&(z<945)
 a=v[:,mask,1]-J[:,0:1,1]
 disp=a-a[171]
 q=hair.astype('d');q-=q.mean(1,keepdims=True);u,sv,vt=np.linalg.svd(q[171].T@q);angles=u@vt;assert np.linalg.det(angles).min()>.999
 res=np.linalg.norm(q-q[171]@angles,axis=2)
 h95=np.percentile(res,95,axis=1)
 pct=np.percentile(disp,[10,50,90],axis=1)
 rec['characters'][name]=dict(count=int(mask.sum()),hairP95=h95.round(5).tolist(),hairMax=res.max(1).round(5).tolist(),y=pct.round(4).tolist(),abs90=np.percentile(abs(disp),90,axis=1).round(4).tolist())
 print(name,int(mask.sum()),'yP10/50/90',pct[:,37].round(3),pct[:,130].round(3),'hairP95/max',round(h95[37],5),round(res[37].max(),5),'hem90abs',np.percentile(abs(disp),90,axis=1)[[13,37,85,130]].round(3))
for k in 'DX':
 a=np.load(home.parent/f'V53.10/Temp/pose{k}.npz');v=a['v']
 add(k,v[:,a['part']==10],a['joints'],v[:,a['part']==7])
for k,z,hh in [('B1',b,np.load(t/'sealHair.npz')['v']),('S',d,d['hair'])]:
 add(k,z['coat'],j,hh)
 delta=np.linalg.norm(hh-hh[-1],axis=2)
 rec['characters'][k]['headLocal']=delta.max(1).tolist()
 print('headlocal',delta.max(),delta[37].max())
 print(k,'stem',z['coat'].shape)
for k,f in [('coat','f'),('skirt','uf')]:
 edge=np.unique(np.sort(np.vstack([d[f][:,[i,i-1]] for i in range(3)]),axis=1),axis=0);v=b[k];w=d[k]
 def length(u):return np.linalg.norm(u[:,edge[:,0]]-u[:,edge[:,1]],axis=2)
 base=length(v);after=length(w)
 diff=np.max(np.linalg.norm(v-w,axis=2),axis=1)
 metrics={}
 for axis,mask in [('纵向',abs(np.diff(v[-1,edge,2],axis=1).ravel())>base[-1]*.707),('横向',abs(np.diff(v[-1,edge,2],axis=1).ravel())<=base[-1]*.707)]:
  m=(base[-1]>=2)&(v[171,edge,2].max(1)<965)&mask
  dev=np.abs(after[:,m]/np.maximum(base[:,m],1.e-7)-1)
  metrics[axis]=dict(count=int(m.sum()),p95Max=float(np.percentile(dev,95,axis=1).max()),maximum=float(dev.max()))
 print(k,metrics,'max',diff.max())
 rec[k]=dict(axes=metrics,delta=diff.tolist())
rec['sway']=d['curve'].tolist()
(s/'metrics.json').write_text(json.dumps(rec,ensure_ascii=False),'utf8')
