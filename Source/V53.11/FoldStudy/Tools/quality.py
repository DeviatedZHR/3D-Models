from pathlib import Path
import sys,json,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from measure import *
import section as sec
R=Path(__file__).resolve().parents[1];T=R/'Temp';A=R/'Audit'
out={}
def save(j):return json.dumps(j,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def stand(geo,frame=171):
 data={}
 for n,(v,t)in geo.items():
  p=v[frame];f=t[frame] if t.ndim==3 else t
  f=f[(p[f,2].max(1)>705)&(p[f,2].min(1)<1150)]
  q=sec.section(p,f,76.3)
  data[n]=q
 def back(n,z):
  y=sec.inter(data[n],z,1)
  return float(y.max())if len(y)else None
 return dict(cut=sec.encode(data),back=sec.encode({n:[back(n,z)for z in [840,870,900,930,960,990,1020,1050]]for n in data}))
def mat(v,t):
 ln=lines(v[0],t);r=lens(v,ln)
 ret={}
 for lab in ['V','H']:
  sel=[n for n in r if n.startswith(lab) and r[n][0]>150]
  mm=np.array([r[n]for n in sel])
  totals=mm.sum(0);r0=totals/totals[0];frac=mm/mm[:,0,None]
  ret[lab]=dict(paths=sel,mm=mm.round(3).tolist(),mean=r0.round(5).tolist(),low=frac.min(0).round(5).tolist(),high=frac.max(0).round(5).tolist())
  print(lab,len(sel),'F150 F160 F171 max',np.round([r0[150],r0[160],r0[171],r0.max()],4),'F160 range',np.round([frac[:,160].min(),frac[:,160].max()],4),'peak',frac.max().round(4),'frame',r0.argmax())
 e=k.edges(t)
 a,b=e.T;length=np.linalg.norm(v[:,a]-v[:,b],axis=2)
 use=(v[0,e,2].mean(1)<1080)&(length[0]>1)
 rel=length[:,use]/length[0,use]
 ret['edge']=np.percentile(rel,[50,95,99,100],axis=1).round(4).tolist()
 print('E',np.round(np.percentile(rel[160],[95,99,100]),3))
 return ret
for tag,folder in [('Y3',R.parent/'Temp'),('Y5',T)]:
 g=sec.getdata(tag);o=out[tag]=dict(stand=stand(g),cloth={})
 print(tag,o['stand']['back'])
 for n in ['Dress','0940']:
  v,t=mesh(n,folder,tag)
  o['cloth'][n]=mat(v,t)
  q=v[160];print(n,'lowest',q[:,2].min())
  o['cloth'][n]['lowest']=round(float(q[:,2].min()),3)
for tag in ['Y3','Y4']:
 orig=R.parent/'Temp' if tag=='Y3'else T
 for file in [tag+'.npy',tag+'_bones.npz',tag+'_coat.npz']:
  p=orig/file;r=T/'disk'/file
  if file.endswith('npy'):
   a,b=np.load(p,mmap_mode='r'),np.load(r,mmap_mode='r');dev=max(abs(x-y).max()for x,y in zip(a,b))
  else:
   a,b=np.load(p),np.load(r)
   dev=max(float(np.max(abs(a[n]-b[n])))for n in a.files if a[n].dtype.kind=='f')
  print('disk',file,dev)
  out[file]=float(dev)
g4=sec.getdata('Y4');g5=sec.getdata('Y5');print('Y4 same as Y5')
for part in ['body','short']:
 a,b=g4[part][0],g5[part][0];out['diff_'+part]=float(np.abs(a-b).max());print(part,out['diff_'+part])
(A/'quality.json').write_text(save(out),'utf8')
