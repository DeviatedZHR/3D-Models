import numpy as np,sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from id541 import draw
T=Path(__file__).resolve().parents[1]/'Temp'
base=np.load(T/'id541data_74c7.npz');p0=base['p'];f0=base['f'];i0=base['id'];keys=base['keys']
body=np.flatnonzero(keys=='0972')[0];fids=np.flatnonzero(i0==body);start=f0[fids].min()
def cam(a=1.5,e=-15,px=446.,py=290.,k=1.37,ref=(0.,-42.,790.)):
 a,e=np.radians([a,e]);eye=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);d=np.cross(r,eye)
 return np.stack([r,d,eye]),np.array(ref),np.array([px,py]),k
def norm(q):return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-14)
def project(change,view,scale=1,full=False):
 M,ctr,offset,k=view
 data=np.load(T/('thigh541'+change+'.npz'));p=data['p'];f=data['f'];n=data['n'];n=n.reshape(-1,3,3)
 if full:
  p=p0.copy();p[start:start+len(data['p'])]=data['p'];f=f0
 P=(p-ctr)@M.T;P[:,:2]=(P[:,:2]*k+offset)*scale
 z,tri=draw(P,f,np.zeros(len(f),dtype='i'),798*scale,687*scale)
 ids=tri[0]
 if full:ids=ids-fids[0];ids[(ids<0)|(ids>=len(data['f']))]=-1
 y,x=np.nonzero(ids>=0);fi=ids[y,x]
 a,b,c=P[f[fi+fids[0]if full else fi],:2].transpose(1,0,2);d=np.stack([x,y],1)-a;b-=a;c-=a
 h=b[:,0]*c[:,1]-b[:,1]*c[:,0];q=(d[:,0]*c[:,1]-d[:,1]*c[:,0])/h;t=(b[:,0]*d[:,1]-b[:,1]*d[:,0])/h
 ns=norm(np.einsum('ijk,ij->ik',n[fi],np.stack([1-q-t,q,t],1)))
 xyz=np.c_[((np.stack([x,y],1)/scale-offset)/k),z[0,y,x]]@M+ctr
 img=np.zeros((*ids.shape,3));img[y,x]=ns
 rad=norm(np.array([-.28,-.46,.86]))
 C=.53+.32*(ns@rad)+.19*np.exp(-((ns@rad-.26)/.09)**2)
 a0=np.full((*ids.shape,3),28,'u1');a0[y,x]=np.clip(255*C[:,None]*[.96,.89,.82],0.,255.).astype('u1')
 return a0,img,ids,xyz
if __name__=='__main__':
 a,n,i,xyz=project('before',cam(),full=True)
 Image.fromarray(a).save(T/'thigh541reg.png')
 for x in [249,355]:
  y=290;r=np.cumsum((i>=0).ravel()).reshape(i.shape)
  print(x,xyz[r[y,x]-1])
