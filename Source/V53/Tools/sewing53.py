"""Surface patterns in the F171 orthographic front plane. All coordinates in mm."""
import numpy as np
def make(p,tri):
 a=p[tri];x,y,z=a.transpose(2,0,1);trix0,trix1,trix2=x.T;triz0,triz1,triz2=z.T
 det=(triz1-triz2)*(trix0-trix2)+(trix2-trix1)*(triz0-triz2);good=abs(det)>1e-4;det[~good]=1
 def locate(px,pz):
  u=((triz1-triz2)*(px-trix2)+(trix2-trix1)*(pz-triz2))/det
  v=((triz2-triz0)*(px-trix2)+(trix0-trix2)*(pz-triz2))/det
  w=np.stack((u,v,1.-u-v),axis=1)
  best=np.where((w.min(1)>=-1e-6)&good,(w*y).sum(1),999)
  j=best.argmin()
  if best[j]>-5:raise ValueError((px,pz))
  ix=tri[j];q=w[j]
  if det[j]<0:ix=ix[::-1];q=q[::-1]
  return ix,q
 idx=[];ww=[];hh=[];faces=[];uv=[];regions=[]
 def rows(path,attrs,fac=1):
  # Narrow turned bands with a rolled edge, or tapering pin tucks.
  off=len(idx);cols=len(attrs)
  for i,(x,z,w,v,amount) in enumerate(path):
   for j,(s,depth) in enumerate(attrs):
    ix,q=locate(x+s*w,z+s*v)
    idx.append(ix);ww.append(q);hh.append(amount*depth*fac);uv.append([i/(len(path)-1),j/(cols-1)])
    if i and j:
     h=len(idx)-1;faces.append([h-cols-1,h-1,h,h-cols])
  regions.append([off,len(idx)])
 # W-shaped lower lip, full taper near the shoulders. The original dark print stays on the textile.
 xn=np.array([0,6,12,18,29,35,37.5,40.0])
 zn=np.array([1396.4,1401.1,1405,1403.5,1393.5,1390.5,1392.4,1396.2])
 xx=np.unique(np.r_[np.linspace(-40.0,40.0,41),xn,-xn])
 line=[(x,np.interp(abs(x),xn,zn)+.48,0,1.,min(1,(40.3-abs(x))/5))for x in xx]
 rows(line,[(-.33,.02),(-.19,.68),(.33,1.19),(1.08,1.25),(1.69,1.03),(2.02,.77),(2.54,.86),(4.32,.53),(6.0,.01)])
 # Falling tucks running away from the high collar. No trim at the fastening.
 for side in [-1,1]:
  for x0,z0,travel,dz,width,depth in [(9.2,1399,6.5,32,3.8,1.13),(22.4,1395,13.,44,4.25,1.38),(32.4,1388,10.7,33.,2.45,.87)]:
   path=[(side*(x0+travel*t**1.28),z0-dz*t,width*(.58+.42*t),0, np.sin(np.pi*t)**.79) for t in np.linspace(.015,.985,16)]
   rows(path,[(-1,.01),(-.58,.39),(-.16,.94),(.09,1.),(.4,.69),(1.,.01)],depth)
 # Follow the front return hem along the actual lower arc. Discontinuous folds are hemmed separately.
 sx=[-102,-80,-56,-30,-18,-13,-7,14,37,50,55,65];sz=[791,792,786,785,784,783,783,784,786,788,790,791]
 for x0,x1 in [(-89,46)]:
  rows([(x,np.interp(x,sx,sz)+10,0,1,min(1.,(x-x0+.4)/15,(x1+.4-x)/15))for x in np.linspace(x0,x1,int((x1-x0)/1.8)+1)], [(-1.6,0),(-.92,.49),(-.33,.87),(.36,.93),(.92,.56),(1.7,0)])
 idx=np.array(idx);ww=np.array(ww);hh=np.array(hh);uv=np.array(uv);faces=np.array(faces)
 v=evaluate(p,idx,ww,hh)
 for k,face in enumerate(faces):
  a,b,c=v[face[:3]]
  if np.cross(b-a,c-b)[1]>0:faces[k]=face[::-1]
 return idx,ww,hh,uv,faces,np.array(regions)
def evaluate(p,idx,ww,hh):
 a,b,c=p[idx].transpose(1,0,2)
 normal=np.cross(b-a,c-a);normal/=np.maximum(1e-12,np.linalg.norm(normal,axis=1,keepdims=True))
 return np.einsum('ij,ijk->ik',ww,p[idx])+hh[:,None]*normal
def measure():
 from pathlib import Path
 d=dict(np.load('Temp/P3.npz'));p=np.load('Temp/naturalP3.npz')['v'][0];tag=d['ids'][d['part']]
 ix=np.flatnonzero(tag=='Dress');tri=d['f'][tag[d['f'][:,0]]=='Dress']-ix[0]
 idx,ww,hh,uv,f,r=make(p[ix],tri);v=evaluate(p[ix],idx,ww,hh)
 print(len(idx),len(f))
 q=np.load('Temp/filmP3.npy',mmap_mode='r')
 for i,j in r:
  a=v[i:j];h=f[(f.min(1)>=i)&(f.max(1)<j)];e=np.c_[h.ravel(),np.roll(h,1,1).ravel()]
  l=lambda u:np.linalg.norm(u[e[:,0]]-u[e[:,1]],axis=1)
  print(i,j,a.min(0).round(2),a.max(0).round(2),np.round([l(v).min(),l(v).max(),max((l(evaluate(pose[ix],idx,ww,hh))/np.maximum(l(v),.3)).max()for pose in q[::7])],2))
 import raster53 as rr
 ids=tag!='0012';ff=d['f'][ids[d['f'][:,0]]];tt=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]]
 rr.save(rr.render(np.vstack([p,v]),np.vstack([ff,tt+len(p)]).astype('i'),0,215,840,545,(0,-40,1367),'clay'),'studysample',98)
if __name__=='__main__':measure()
