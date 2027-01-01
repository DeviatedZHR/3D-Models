"""Independent inspection of chronological stages, not a pass flag from the solver."""
import numpy as np,sys,os, json,time
from pathlib import Path
from pose import *
from concurrent.futures import ThreadPoolExecutor as Pool
sys.path.insert(0,str(root/'Validation'))
import scan
def cloth_axes(k):
 a=37 if k==938 else 64
 p=xyz[sel(k)];return (p-bind[a])@unit(bind[a+4]-bind[a])
def capture(tag,src,bodyRoot):
 a=read(tag);m=scan.matrices(a);body=dict(np.load(bodyRoot/'body.npz'));p=body['pos']*1000.;T=body['faces']
 D=dict(np.load(bodyRoot/'Delta'/(tag+'.npz')))
 def bodypos(i):
  v=scan.skin(p.astype(float),body['ids'],body['weights'].astype(float),m[i])
  v[D['body_idx']]+=D['body'][i]*1000.
  return v
 points=[p];faces=[T];reg=[scan.tag_faces(T,body['region'])];c=[np.where(np.isin(reg[0],[4,5,6,7]),1,2)]
 order=[938,939,940,944,946]
 for k in order:
  u=tris(k);faces.append(u+sum(map(len,points)));points.append(xyz[sel(k)]*1000)
  lbl=np.full(len(u),6,'i')
  if k<940:
   t=cloth_axes(k)[u].mean(1)
   lbl=np.where(t<.067,3,np.where(t<.25,4,5))
  c.append(lbl)
 F=np.vstack(faces).astype('i');V=np.vstack(points);g=np.concatenate(c).astype('i')
 rows,nodes,_=scan.build_forest(V,F,np.zeros(len(F),'i'))
 F=F[rows];group=g[rows]
 # Test every pair of sleeve and body or clothing triangles.
 def measure(i):
  A=[bodypos(i)];T=[]
  for label,store in src.items():
   f=np.concatenate(A+[store[k][i]*1000 for k in order])
   result=scan.intersect(f,F,F,nodes,group)
   T.append(np.concatenate([result[a,3:6,:2]for a in (1,2)]+[result[3:6,6,:2]]))
  return T
 with Pool(5)as pool:data=np.array([measure(0),*pool.map(measure,range(1,len(m)))])
 for key,row in zip(src,data.transpose(1,0,2,3)):
  h=row[:,:6,0].sum(1);s=row[:,6:,0].sum(1)
  print(key,'body',int((h>0).sum()),int(h.sum()),'main',int((s>0).sum()),int(s.sum()),'zones',row[:,:,0].sum(0).astype(int),flush=True)
 return data
def inspect(tag,joint=None):
 f=dict(np.load(root/'Scratch'/('probe_'+tag+'.npz')))
 src={}
 for stage in ['base','pose','pre','final']:
  src[stage]={k:f[stage+str(k)] for k in [938,939,940,944,946]}
 src['noFit']={k:f[('pre'if k<940 else 'final')+str(k)]for k in [938,939,940,944,946]}
 if not joint:
  # V47 final fitting followed by its existing 3 outer-contact steps.
  from tissue import kernels,spread
  from contact import push,samples
  R,B=matrices(read(tag));r=R[:,1];b=B[:,1:2]
  def local(x):return (x-b)@r+bind[1]
  j=local(B)
  T=src['final'].copy()
  obs=np.concatenate([local(T[k])[:,samples(k,.012)]for k in [940,944,946]],axis=1)
  for sg,k,a in [(1,938,37),(-1,939,64)]:
   v=j[:,a+2]*.65+j[:,a+4]*.35;v[:,0]+=sg*.069;v[:,1]*=1.23;v[:,2]=0.
   n=unit(blur(v,.81))
   p=xyz[sel(k)];K=kernels(p,.033);h=ease(p[:,2],1.298,1.235)
   X=local(T[k])
   for i in range(3):
    q=push(X,obs,n[:,None],.067,.012,.083 if i==0 else .032,.18)
    X+=spread(K,q*h[None,:,None],.62,.85)*[1.12,1.03,.95][i]
   T[k]=(X-bind[1])@r.transpose(0,2,1)+b
  src['fitFirst']=T
 if joint:
  src={}
  a=dict(np.load(root/'Scratch'/('joint_'+tag+'.npz')))
  for stage in ['base','pose','pre','fit','final']:
   src['V48'+stage]={k:a[(stage if k<940 or stage!='fit' else 'pre')+str(k)]for k in [938,939,940,944,946]}
 for k in [938,939]:
  t=cloth_axes(k);active=(t>.067)&(t<.292)
  dx=(f['final'+str(k)]-f['pre'+str(k)])*1000
  print(k,active.sum(),np.percentile(length(dx[:,active]),[0,50,95,100]),dx[...,0].min(),dx[...,0].max(),flush=True)
 raw=capture(tag,src,root/'Baseline/Anatomy'if not joint else root/'Anatomy')
 dest=root/'Baseline'if not joint else root/'Release'
 np.savez_compressed(dest/(tag+'_stages.npz'),labels=list(src),values=raw)
if __name__=='__main__':inspect(sys.argv[1],len(sys.argv)>2)
