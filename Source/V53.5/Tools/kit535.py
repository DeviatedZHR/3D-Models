from pathlib import Path
import numpy as np,sys,os,json,time
R=Path(__file__).resolve().parents[1];U=R/'Temp';H=R.parent/'V53.3';A=R/'Audit';X=R.parent/'V53.4'
s=np.load(H/'Temp/S1.npz');lab=s['ids'][s['part']];ids=s['ids'];v=s['v'][0].astype('d');F=s['f'];fl=lab[F[:,0]]
d=np.load(X/'Temp/result.npz');q=d['p'];T=d['f']
def body():
 p=np.load(U/'body.npy').copy()
 if (U/'rig.npz').exists():
  k=np.load(U/'rig.npz')['p'];p[q[:,2]>1370]=k[q[:,2]>1370]
 return p
def lens(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(1.e-9,lens(x)[...,None])
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2*x)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def edges(f):return np.unique(np.sort(np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()],axis=1),axis=0)
def select(names):return np.isin(lab,names.split())
def original(k):
 if k==171:return np.load(H/'Temp/naturalS1.npz')['v'][0]
 return np.load(H/'Temp/filmS1.npy',mmap_mode='r')[k]
head='0009 0010 0012 0422 0423 0538 0539 '+' '.join(n for n in ids if '0540'<=n<='0558')
shell='0937 0938 0939 0940 0941 0942 0943 0974'
extra='0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728 0952 0953 0948 0949 0950'
buckle='Metal Seat Pin'
shirt='Dress '+shell+' '+extra+' '+buckle+' Middle Turn Cascade'
sock='0959 0960 0965 0966'
shoe='0961 0962 0963 0964'
cuff='0935 0936 0954 0955 0956 0958 0000'
skin='0972';nik='0973'
