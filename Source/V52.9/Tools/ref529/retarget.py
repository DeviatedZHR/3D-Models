"""Numerical LBS for BDEF1/2/4. Transfer the measured motion of each shoulder root relative to the chest.
Orient arms to measured world axes. Transfer relative finger rotations. Static helpers follow
their own parent, no additional axial torsion or external MMD physics is introduced."""
from pathlib import Path
import numpy as np,sys
from scipy.spatial.transform import Rotation
T=Path(__file__).resolve().parent
V=T.parents[1];D=V/'Temp/ref'
def unit(a):return a/np.linalg.norm(a)
def swing(x,y):
 a,b=unit(x),unit(y)
 v=np.cross(a,b);u=np.linalg.norm(v)
 return Rotation.from_rotvec(np.arctan2(u,a@b)*v/max(u,1e-12)).as_matrix()
def place(m,s,j):
 h,t,r=[dict(zip(s['bn'],s[k][j]))for k in ['h','t','r']]
 loc,par,n,p,ids,w=[m[k]for k in ['loc','parents','n','p','ids','ws']];n=n.tolist()
 R=np.zeros((len(n),3,3));q=np.zeros_like(loc);absr={};childr={};shift={}
 for i,name in [(13,'Spine'),(14,'Spine'),(15,'RibCage'),(16,'Chest'),(17,'Neck'),(18,'Head')]:
  absr[i]=r['DEF-'+name]
 for label,side in [('左','.L'),('右','.R')]:
  b=n.index(label+'肩');absr[b]=r['DEF-Shoulder'+side]
  arm='DEF-Shoulder'+side;ch='DEF-Chest';rest=dict(zip(s['bn'],s['h'][0]))
  shift[b]=h[arm]-h[ch]-r[ch]@(rest[arm]-rest[ch])
  for a,c,u in [('腕','ひじ','UpperArm_1'),('ひじ','手首','Forearm_1'),('手首','中指１','Wrist')]:
   i=n.index(label+a);k=n.index(label+c);u='DEF-'+u+side
   R0=r[u];absr[i]=swing(R0@(loc[k]-loc[i]),t[u]-h[u])@R0
  i=n.index(label+'ダミー')+1
  for finger in ['Thumb','Index','Middle','Ring','Pinky']:
   parent='DEF-Wrist'+side
   for l in range(1,4):
    u=f'DEF-Finger_{finger}{l}'+side;childr[i]=r[parent].T@r[u];parent=u;i+=1
  for a,u in [('足','Thigh_1'),('ひざ','Knee_1'),('足首','Foot'),('つま先','Toes')]:
   absr[n.index(label+a)]=r['DEF-'+u+side]
   absr[n.index(label+(a+'D' if a!='つま先'else'足先EX'))]=r['DEF-'+u+side]
 done=set()
 def fk(i):
  if i in done:return
  pr=par[i]
  if pr>=0:fk(pr)
  R[i]=absr[i] if i in absr else (R[pr]@childr[i] if i in childr else R[pr] if pr>=0 else np.eye(3))
  q[i]=loc[i] if pr<0 else q[pr]+R[pr]@(loc[i]-loc[pr])
  if i in shift:q[i]+=shift[i]
  done.add(i)
 for i in range(len(n)):fk(i)
 v=np.sum(w[:,:,None]*(q[ids]+np.einsum('vnij,vnj->vni',R[ids],p[:,None,:]-loc[ids])),axis=1)
 return v,q,R
if __name__=='__main__':
 s=dict(np.load(D/'sequence.npz'))
 for k in 'DX':
  m=dict(np.load(D/(k+'.npz')))
  assert np.max(abs(m['ws'].sum(1)-1))<1.e-5 and m['cnt'][3:].sum()==0
  vv=[];qq=[];rr=[]
  for j,f in enumerate(s['f']):
   v,q,r=place(m,s,j);vv.append(v.astype('f'));qq.append(q);rr.append(r)
   if f in [1,13,25,37,85,97]:print(k,f,'x',v[:,0].min().round(1),v[:,0].max().round(1),'Z',v[:,2].min().round(1),v[:,2].max().round(1),'right',q[65].round(2),'left',q[39].round(2))
  np.savez(D/(k+'seq.npz'),v=vv,q=qq,r=rr,f=s['f'],pose_sha=s['pose_sha'])

