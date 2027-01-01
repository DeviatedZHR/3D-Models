"""Fit motion of zoned skin helpers in bind space. PCA correctives for residual articulation only."""
import numpy as np,sys,json,time
from pathlib import Path
from scipy.spatial.transform import Rotation
from scipy.sparse import csr_matrix
p=Path(__file__).resolve().parent
t0=time.time()
R=np.load(p/'rest.npz');M=np.load(p/'motion.npz');U=np.load(p/'face.npz');P=np.load(p/'map.npz')
rec=json.loads((p/'rec.json').read_text());sv=json.loads((p/'survey.json').read_text('utf8'))
bn=list(R['bones']);lens=list(R['length']);par={}
def parent(n):
 s=n[-2:]
 if n.startswith('DEF-Finger'):return 'DEF-Wrist'+s if n[-3]=='1'else n[:-3]+str(int(n[-3])-1)+s
 if n.startswith('V36-Rigid-'):return 'DEF-'+n[10:]
 if n.startswith('V36-Wing'):return 'DEF-Spine'
 if n.startswith('DEF-clothes'):return 'DEF-Spine'
 for a,b in [('UpperArm_1','Shoulder'),('UpperArm_2','UpperArm_1'),('Forearm_1','UpperArm_2'),('Forearm_2','Forearm_1'),('Wrist','Forearm_2'),('Thigh_2','Thigh_1'),('Knee_1','Thigh_2'),('Knee_2','Knee_1'),('Foot','Knee_2'),('Toes','Foot')]:
  if n=='DEF-'+a+s:return 'DEF-'+b+s
 if 'Shoulder' in n or n.startswith('V36-'):return 'DEF-Chest'
 return {'DEF-Neck':'DEF-Chest','DEF-Head':'DEF-Neck','DEF-Chest':'DEF-RibCage','DEF-RibCage':'DEF-Spine','DEF-Spine':'Root'}.get(n,'DEF-Spine')
par={n:parent(n)for n in bn}
assert not(set(par.values())-set(bn)-{'Root'}),par
def clean(a):
 b=a.astype(float);r=b[...,:3,:3];q,w,e=np.linalg.svd(r);b[...,:3,:3]=q@e;return b
bind=clean(R['mat']);motion=clean(M['mat']);T=len(motion)
h=np.load(p/'extra/hold.npz');sp=clean(h['mat'][:,[list(h['names']).index(n) for n in bn]])
D=motion@np.linalg.inv(bind);DH=sp@np.linalg.inv(bind)
def rest(k):return P[str(k)+'x']
def mapping(k):
 k=str(k)
 if k+'i'not in P:return None
 i=P[k+'i'];w=P[k+'w']
 return csr_matrix((w.ravel(),(np.repeat(np.arange(len(i)),3),i.ravel())),(len(i),rec[k][0]))
def mapped(k,x):
 A=mapping(k)
 if A is None:return x
 return (A@x.transpose(1,0,2).reshape(x.shape[1],-1)).reshape(A.shape[0],len(x),x.shape[2]).transpose(1,0,2)
def top(w):
 idx=np.argpartition(w,-4,axis=1)[:,-4:];y=np.take_along_axis(w,idx,1);y[y<.0001]=0;y/=y.sum(1,keepdims=True);return idx.astype('i'),y.astype('f')
def weights(k):
 m=np.zeros((rec[str(k)][0],len(bn)),'f');i=R['i'+str(k)];w=R['w'+str(k)]
 np.add.at(m,(np.arange(len(m))[:,None],i),w)
 a=mapping(k);return m if a is None else a@m
def blend(d,w,idx,start,end):
 z=d[start:end,:,:3].astype('f');out=0
 for i in range(4):out=out+z[:,idx[:,i]]*w[None,:,i,None,None]
 return out
def fithelpers(k,V,y,x):
 global bind,motion,D,sp,DH
 # Novel motion inherits its actual parent or girdle rotation, never main take offsets.
 pts=rest(k);X,Y,Z=pts.T;N=len(bn);cs=[];F=[];B=[]
 def group(label,base,J,q,loop=False):
  old=base
  for n in range(J):
   name=label+'_'+str(n+1);mask=q[:,n];idx=bn.index(base)
   a=np.average(pts,axis=0,weights=mask+.0000002);par[name]=old;old=name
   cs.append((name,idx,a));F.append(mask)
 if k==538:
  H=mapped(k,R['hair538'][None])[0];classes=['Fringe','TempleL','TempleR','BackL','BackR']
  for i,label in enumerate(classes):
   w=H[:,6+i];u=np.clip((1.66-Z)/(.141 if i==0 else .253),0,1)
   split=X if i==0 else Y
   z=np.clip(.5+(split-np.average(split,weights=w+.000001))/(.04 if i==0 else .055),0,1)
   for j,g in enumerate((1-z,z)):
    q=np.maximum(1-abs(3*u[:,None]-np.arange(1,4)),0)
    group('Hair_'+label+'_'+str(j),'DEF-Head',3,w[:,None]*g[:,None]*q)
 elif k in (940,944,946):
  u=np.clip((1.028-Z)/.227,0,1);a=np.arctan2(Y,X)
  num=2 if k==944 else 6
  l=np.linspace(-1.05,1.05,num)if num==2 else np.arange(num)*np.pi/3
  t=np.exp((np.cos(a[:,None]-l[None,:])-1)*5);t/=t.sum(1,keepdims=True)
  for j in range(num):
   q=np.maximum(1-abs(2*u[:,None]-np.arange(1,3)),0)
   group('Drape_'+str(k)+'_'+str(j),'DEF-Spine',2,q*t[:,j:j+1]*.64)
 elif k in (938,939,941,942,948,949,950):
  base=bn[V.sum(0).argmax()]
  u=np.clip((Z.max()-Z)/(Z.max()-Z.min()),0,1)
  group(('Sleeve_' if k<948 else 'Silk_')+str(k),base,2,np.maximum(1-abs(2*u[:,None]-np.arange(1,3)),0)*(.63 if k>=941 else .27))
 if not cs:return V
 F=np.array(F).T;F/=np.maximum(1,F.sum(1,keepdims=True))
 V=np.c_[V*(1-F.sum(1,keepdims=True)),F].astype('f')
 I,W=top(V);V[:]=0;V[np.arange(len(I))[:,None],I]=W
 A=np.repeat(np.eye(4)[None],len(cs),axis=0)
 for j,(name,base,pos) in enumerate(cs):
  v=pos+.009*np.array([0.,0.,1.])
  A[j,:3,3]=v;A[j,:3,:3]=np.array([[1,0,0],[0,0,1],[0,-1,0]])
  bn.append(name);lens.append(.035 if k!=538 else .042)
 ii=[q[1]for q in cs]
 B=D[:,ii].copy();D=np.concatenate([D,B],1);DH=np.concatenate([DH,DH[:,ii]],1)
 f=V[:,N:];pinv=np.linalg.solve(f.T@f+.43*np.eye(len(cs)),f.T).astype('f')
 delta=[]
 for t in range(0,T,12):
  g=blend(D,W,I,t,t+12);z=(g[:,:,:,:3]@x[None,:,:,None])[...,0]+g[:,:,:,3]
  delta.append(pinv@(y[t:t+12]-z))
 r=np.concatenate(delta);r*=np.minimum(1.,(.045 if k==538 else .119)/np.maximum(1.e-8,np.linalg.norm(r,axis=-1,keepdims=True)))
 D[:,N:,:3,3]+=r
 bind=np.concatenate([bind,A]);return V
def stats(v):return [round(float(x)*1e3,4)for x in (v.mean(),np.percentile(v,95),v.max())]
def err(y):return np.sqrt(np.sum(y*y,axis=-1))
Aout={};report={}
final='fix'in sys.argv
if final:
 pressure=np.load(p/'fix/pressure.npz');inp=np.load(p/'fix/input.npz')
for ks,o in rec.items():
 k=int(ks);x=rest(k);v=weights(k);src=p/('s%d.npy'%k)
 info=report[k]={}
 if src.exists():
  Z=np.load(src,mmap_mode='r')
  if final and sv[k]['n'] in pressure['names']:
   m=list(pressure['names']).index(sv[k]['n']);index=list(inp['names']).index(sv[k]['n'])
   if f'mode{m}' in pressure and len(pressure[f'mode{m}']):
    add=(pressure[f'coef{m}']@pressure[f'mode{m}'].reshape(len(pressure[f'mode{m}']),-1)).reshape(Z.shape)
    rot=np.einsum('vk,tvkij->tvij',inp[f'W{index}'],inp['R'][1:,inp[f'I{index}']])
    Z=Z+(rot@add[:,:,:,None])[...,0]
    info['pressure']=float(np.abs(add).max())
  y=mapped(k,Z-R['x'+ks][None])+x[None]
  v=fithelpers(k,v,y,x)
  ii,w=top(v)
  # solve local displacement, blocks avoid giant T*N*M tensors
  residual=np.empty_like(y,dtype=np.float32)
  for t in range(0,T,16):
   g=blend(D,w,ii,t,t+16);a=g[:,:,:,:3];dif=y[t:t+16]-g[:,:,:,3]-(a@x[None,:,:,None])[...,0]
   q=a[:,:,:,0];r=a[:,:,:,1];s=a[:,:,:,2];u=np.cross(r,s);det=(q*u).sum(2)
   out=np.stack([(u*dif).sum(2),(np.cross(s,q)*dif).sum(2),(np.cross(q,r)*dif).sum(2)],2)
   residual[t:t+16]=out/np.maximum(det,.042)[:,:,None]
  info['raw']=stats(err(residual));keys=[];basis=[];coeff=[]
  if k in [10,12,422,423]:
   u=M['val'];c=dict(zip(M['ctrl'],u.T));base=U[ks+'Base']
   for j,label in enumerate(['gazeX','gazeY','left','down','blink','half','smile','joy','surprise','puzzled','focus','aa','ee','oh','closedJoy']):
    coef=c.get(label)
    if label=='left':coef=-c['gazeX']
    if label=='down':coef=-c['gazeY']
    if label=='half':coef=1-abs(c['blink']*2-1)
    if label=='closedJoy':coef=c['blink']*c['joy']
    pt=U[ks+label]-base
    if label=='half':pt-=.5*(U[ks+'blink']-base)
    if label=='closedJoy':pt-=U[ks+'blink']+U[ks+'joy']-2*base
    pt=mapped(k,pt[None])[0]
    if err(pt).max()<.000004:continue
    if k!=10 and err(pt).max()<.00001:continue
    keys.append(['LookRight','LookUp','LookLeft','LookDown','Blink','LidArc','Smile','Joy','Surprise','Doubt','Focus','Aa','Ee','Oh','HappyLid'][j])
    coef=coef.clip(0,1);basis.append(pt);coeff.append(coef)
    residual-=coef[:,None,None]*pt[None]
  modes={10:5,12:2,422:3,423:3,538:11,559:5,844:26,848:26,849:14,850:11,935:4,936:4,937:4,938:18,939:18,940:39,941:17,942:17,943:10,944:27,946:43,948:6,949:6,950:6,951:19,955:6,956:6,959:6,960:6}.get(k,2)
  B=residual.reshape(T,-1)
  if np.max(abs(B))>.000045:
   wv,vec=np.linalg.eigh(B@B.T)
   n=min(modes,(wv>1.e-7).sum())
   if n:
    Q=vec[:,-n:][:,::-1];Q/=np.max(abs(Q),0,keepdims=True)
    # Fit each mode in relative local space. Signed drivers, unrestricted interpolation.
    Y=(Q.T@B)/(Q*Q).sum(0)[:,None];B-=Q@Y
    keys+=['Fit_%04d_%02d'%(k,h)for h in range(n)];basis.extend(Y.reshape(n,len(x),3));coeff.extend(Q.T)
  if keys:
   Aout[ks+'k']=keys;Aout[ks+'d']=np.array(basis,'f');Aout[ks+'c']=np.array(coeff,'f')
  info['n']=len(keys);info['post']=stats(err(B.reshape(residual.shape)))
  print(k,info,round(time.time()-t0,2),flush=True)
 ii,w=top(v);Aout[ks+'i']=ii;Aout[ks+'w']=w
np.savez(p/('fit.npz'if final else 'trial.npz'),**Aout,names=bn,par=[par[n]for n in bn],length=lens,rest=bind,pose=D@bind,hold=DH@bind)
(p/('fit.json'if final else 'trial.json')).write_text(json.dumps(report,indent=1))
print('DONE',len(bn),time.time()-t0)
