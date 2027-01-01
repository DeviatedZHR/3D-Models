import sys,hashlib,json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];Y=R.parent/'V53.14'
sys.path.insert(0,str(R.parent/'V53.11/FoldStudy/Tools'))
from measure import mesh,lines,lens,k
def summary(tag):
 folder=R/'Temp'if tag=='C1' else R/'Temp/disk'
 out={}
 for n in ('Dress','0940'):
  if n=='Dress':
   d=np.load(folder/(tag+'_dress.npz'));v,t=d['p'],d['f']
  else:v,t=mesh(n,folder,tag)
  v=v.astype('d')
  r=lens(v,lines(v[0],t))
  e=k.edges(t);a,b=e.T
  lengths=np.linalg.norm(v[:,a]-v[:,b],axis=-1);z=v[0,e,2].mean(1)
  mask=(z<1080)&(lengths[0]>1.)
  ratios=lengths[:,mask]/lengths[0,mask]
  rows=out[n]={'P95':np.percentile(ratios,95,axis=1),'max':ratios.max(1),'P99':np.percentile(ratios,99,axis=1),'n':int(sum(mask))}
  for direction in ['V','H']:
   g={key:ar for key,ar in r.items() if key.startswith(direction) and ar[0]>150}
   m=np.array(list(g.values()))
   rows[direction]=m.sum(0)/m[:,0].sum()-1
   rows[direction+'abs']=abs(m/m[:,0,None]-1).max(0)
   rows[direction+'lines']=g
  print(tag,n,'lengths',len(rows['Vlines']),len(rows['Hlines']))
  for lab in ['V','H','Vabs','Habs','P95','P99','max']:
   a=rows[lab];ii=abs(a[130:]).argmax()+130
   print(lab,round(a[ii],5),ii,round(a[160],5),round(a[165],5))
 vv=json.loads(((folder if tag=='B1' else R/'Audit')/(tag+'.json')).read_text())
 out['shorts']={'max':[s['shortmax']for s in vv['frames']],'P99':[s['p99']for s in vv['frames']]}
 return out
def delta(a,b):return float(np.max(np.abs(a.astype('d')-b)))
def read(folder,tag):
 return np.load(folder/(tag+'.npy'),mmap_mode='r')
def compare():
 a=read(Y/'Temp','B1');b=read(R/'Temp/disk','B1');c=read(R/'Temp','C1')
 assert a.shape==b.shape==c.shape
 dif={'control':max(delta(a[i],b[i])for i in range(len(b))),'body':max(delta(b[i,len(k.v):len(k.v)+len(k.q)],c[i,len(k.v):len(k.v)+len(k.q)])for i in range(len(b)))}
 for ext in ['bones','coat','extra','dress']:
  for u,t,v,w,ke in [(Y/'Temp','B1',R/'Temp/disk','B1','control'),(R/'Temp/disk','B1',R/'Temp','C1','main')]:
   if ke=='main' and ext!='bones':continue
   p,q=[np.load(y/(n+'_'+ext+'.npz'))for y,n in [(u,t),(v,w)]]
   dif[ke+'_'+ext]={n:delta(p[n],q[n]) if p[n].dtype.kind in 'ufib' else str(np.array_equal(p[n],q[n])) for n in p.files}
 for ext in ('extra','bones','coat','dress'):
  if ext=='dress':continue
  if ext!='bones':dif.pop('main_'+ext,None)
 dif['shorts']=max(delta(b[j,-2088:],c[j,-2088:])for j in range(172))
 src=np.load(Y/'Tools/dress14.npz')
 old=np.load(R/'Temp/disk/B1_dress.npz')['p'];new=np.load(R/'Temp/C1_dress.npz')['p']
 ids=np.load(R/'Tools/inner15.npz')['i']
 band=src['base'][:,2]<1078
 dif['hem']=delta(new[:,band],old[:,band]);dif['hemPoints']=int(band.sum())
 dif['panel']=max(delta(new[i,np.delete(np.arange(len(band)),ids)],old[i,np.delete(np.arange(len(band)),ids)])for i in range(len(new)))
 dif['rim']=float(np.linalg.norm((new-old)[:,ids],axis=-1).max())
 lock=np.array([i for i in range(len(k.v))if k.lab[i] not in ['0940','Dress']])
 dif['other']=max(delta(b[j,lock],c[j,lock])for j in range(172))
 print(dif)
 return dif
def conv(a):
 if isinstance(a,dict):return {k:conv(v)for k,v in a.items()}
 if isinstance(a,np.ndarray):return a.round(7).tolist()
 return a
if __name__=='__main__':
 out={n:summary(n) for n in ['B1','C1']}
 out['dif']=compare()
 out['blend']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [*list((Y/'Blender').glob('*.blend')),*list((R/'Blender').glob('*.blend'))]}
 (R/'Audit/readback.json').write_text(json.dumps(conv(out),ensure_ascii=False,allow_nan=False),'utf8')
