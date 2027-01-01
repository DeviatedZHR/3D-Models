"""Read a BVH strictly, evaluate complete source FK before real-time SLERP resampling.
Right handed convention. Intrinsic Euler order comes from each CHANNELS line.
The additional CMU calibration sample is kept for calibration only, never played.
"""
from pathlib import Path
from scipy.spatial.transform import Rotation as R,Slerp
import numpy as np,re,hashlib

def deform(r,v):
 return np.einsum('...ij,...j->...i',r,v)
def length(x):
 return np.linalg.norm(x,axis=-1)
def unit(x):
 return x/np.maximum(length(x)[...,None],1.e-10)
def inv(m):
 return m.swapaxes(-1,-2)
def frame(x,z):
 x=unit(x); y=unit(np.cross(z,x)); z=unit(np.cross(x,y))
 return np.stack((x,y,z),axis=-1)
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3.-2*t)
def axis(x,y,z):
 return R.from_rotvec(np.stack(np.broadcast_arrays(x,y,z),axis=-1)).as_matrix()

class Bvh:
 def __init__(self,file):
  self.path=Path(file)
  b=self.path.read_bytes()
  self.sha=hashlib.sha256(b).hexdigest()
  if b[:8]==b'version ':raise ValueError("Git LFS pointer, actual BVH missing")
  data=b.decode('utf-8-sig',errors='replace')
  hdr,motion=re.split(r'\bMOTION\b',data,maxsplit=1)
  lex=iter(re.findall(r'\S+',hdr.replace('{',' { ').replace('}',' } ')))
  self.names=[];self.offset=[];self.parent=[];self.channels=[];ptr=0
  def read(k,parent):
   nonlocal ptr
   i=len(self.names)
   if k=='End':assert next(lex)=='Site';name=self.names[parent]+':End'
   else:name=next(lex)
   self.names.append(name); self.parent.append(parent)
   assert next(lex)=='{';assert next(lex)=='OFFSET'
   self.offset.append([float(next(lex)) for _ in range(3)])
   if k!='End':
    assert next(lex)=='CHANNELS'
    ct=int(next(lex));channels=[next(lex) for _ in range(ct)]
   else:ct=0;channels=[]
   self.channels.append([(s[0].upper(),s[1:].lower(),ptr+j)for j,s in enumerate(channels)])
   ptr+=ct
   while True:
    n=next(lex)
    if n=='}':break
    assert n in ('JOINT','End'),(name,n)
    read(n,i)
  assert next(lex)=='HIERARCHY';assert next(lex)=='ROOT'
  read('ROOT',-1)
  m=re.search(r'Frames\s*:\s*(\d+)\s*Frame\s*Time\s*:\s*([\d.eE+-]+)',motion)
  self.count=int(m[1]);self.dt=float(m[2])
  self.raw=np.fromstring(motion[m.end():],sep=' ').reshape(self.count,ptr)
  assert np.isfinite(self.raw).all()
  self.offset=np.array(self.offset);self.idx={n:i for i,n in enumerate(self.names)}
  self.mode='cmu' if file.parent.name.lower()=='cmu' or 'LHipJoint' in self.idx else 'bandai' if file.parent.name.lower()=='bandai' or self.names[0]=='joint_Root' else 'hold'
  self.first=1 if self.mode=='cmu' else 0
 def fk(self,start=0,end=None):
  raw=self.raw[start:end];n=len(raw)
  P=np.empty((n,len(self.names),3));M=np.empty((n,len(self.names),3,3))
  for i,(ch,p)in enumerate(zip(self.channels,self.parent)):
   xyz=np.broadcast_to(self.offset[i],(n,3)).copy()
   rotseq='';angles=[]
   for a,t,j in ch:
    if t=='position':xyz[:,'XYZ'.index(a)]=raw[:,j] # explicit BVH positions replace offsets, notably Bandai
    elif t=='rotation':rotseq+=a;angles.append(raw[:,j])
    else:raise ValueError((t,j))
   q=R.from_euler(rotseq,np.stack(angles,-1),degrees=True).as_matrix() if rotseq else np.eye(3)
   if p<0:M[:,i]=q;P[:,i]=xyz
   else:M[:,i]=M[:,p]@q;P[:,i]=P[:,p]+deform(M[:,p],xyz)
  return P,M
 def resample(self,start,stop,fps=24):
  start=max(start,self.first);stop=min(self.count-1,stop)
  assert stop>start
  p,m=self.fk(start,stop+1);times=np.arange(len(p))*self.dt
  to=np.arange(round(times[-1]*fps)+1)/fps
  to=np.minimum(to,times[-1]);L=np.arange(len(p))
  x=(to/self.dt).clip(0,L[-1]);i=np.floor(x).astype(int).clip(0,len(p)-2)
  pv=p[i]+(x-i)[:,None,None]*(p[i+1]-p[i])
  rv=np.empty((len(to),len(self.names),3,3))
  for j in range(len(self.names)):rv[:,j]=Slerp(times,R.from_matrix(m[:,j]))(to).as_matrix()
  return pv,rv
if __name__=='__main__':
 import sys
 for k in sys.argv[1:]:
  f=Path(k);v=Bvh(f)
  print(f,v.count,v.dt,'sec',(v.count-1)*v.dt)
  p,m=v.fk(0,2)
  for i,n in enumerate(v.names):print(i,n,v.parent[i],np.round(v.offset[i],3),'channels',''.join(a+b[:1] for a,b,c in v.channels[i]),'P0 P1',p[:,i].round(2).tolist())

