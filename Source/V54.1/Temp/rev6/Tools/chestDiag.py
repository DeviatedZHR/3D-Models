from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont
from numba import njit
R=Path(__file__).resolve().parents[1];T=R/'Temp';G=np.load(T/'id541data_6d16.npz')
p=G['p'];f=G['f'];ids=G['id'];names=G['keys']
main=['0937','0943','0940','Facing','0972','Dress','0938','0939','Other','BG']
colors=np.array([[32,115,185],[255,194,72],[36,160,113],[172,73,180],[242,155,121],[236,245,253],[25,198,204],[25,198,204],[106,114,134],[28,36,53]],'u1')
labels=np.array([main.index(k) if k in main else main.index('Other') for k in names])[ids]
@njit
def draw(u,faces,grp,w,h):
 z=np.full((9,h,w),-1.e10,np.float32);fi=np.full((9,h,w),-1,np.int32)
 for idx in range(len(faces)):
  k=grp[idx]
  a,b,c=u[faces[idx,0]],u[faces[idx,1]],u[faces[idx,2]]
  l=max(0,int(np.ceil(min(a[0],b[0],c[0]))));r=min(w-1,int(np.floor(max(a[0],b[0],c[0]))))
  t=max(0,int(np.ceil(min(a[1],b[1],c[1]))));d=min(h-1,int(np.floor(max(a[1],b[1],c[1]))))
  x1=b[0]-a[0];y1=b[1]-a[1];x2=c[0]-a[0];y2=c[1]-a[1];area=x1*y2-x2*y1
  if abs(area)<1.e-10:continue
  for y in range(t,d+1):
   for x in range(l,r+1):
    q=((x-a[0])*y2-(y-a[1])*x2)/area
    m=((y-a[1])*x1-(x-a[0])*y1)/area
    if q<0 or m<0 or q+m>1:continue
    dep=a[2]+q*(b[2]-a[2])+m*(c[2]-a[2])
    if dep>z[k,y,x]:
     z[k,y,x]=dep;fi[k,y,x]=idx
 return z,fi
def view(az=39,el=40,ctr=(0,-30,1350),width=443,w=1000,h=734):
 a,e=np.radians([az,el]);eye=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);d=np.cross(r,eye)
 M=np.stack([r,d,eye]);xy=(p-ctr)@M.T
 xy[:,:2]=xy[:,:2]*w/width+[w/2-.5,h/2-.5]
 return M,draw(xy,f,labels,w,h)
def shown(z):
 k=z.argmax(0);k[z.max(0)<-1.e9]=9;return k
def save(n,az,el,ctr,width,w,h):
 M,(z,fi)=view(az,el,ctr,width,w,h)
 vis=shown(z)
 np.savez(T/f'chestDiag{n}.npz',z=z,faces=fi,visible=vis,matrix=M,ctr=ctr,width=width,az=az,el=el,labels=np.array(main),sha=G['sha'])
 Image.fromarray(colors[vis]).save(T/f'chestDiag{n}.png')
 print(n,[(main[i],np.count_nonzero(vis==i))for i in range(10)],flush=True)
def geo(k):
 a=f[names[ids]==k]
 pts=p[a.min():a.max()+1]
 return pts,a-a.min()
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x)[...,None],1.e-8)
def nn(key,vs):
 import open3d as od
 t=od.t.geometry.RaycastingScene(nthreads=2)
 c,g=geo(key);t.add_triangles(od.core.Tensor.from_numpy(c.astype('f')),od.core.Tensor.from_numpy(g.astype('uint32')))
 s=t.compute_closest_points(od.core.Tensor.from_numpy(np.ascontiguousarray(vs,'f')),nthreads=2)
 return s['points'].numpy(),s['primitive_normals'].numpy(),s['primitive_ids'].numpy()
def find(key='0940',side=1):
 v,g=geo(key);a,b,c=v[g].transpose(1,0,2);n=np.cross(b-a,c-a);m=np.zeros_like(v)
 for i in range(3):np.add.at(m,g[:,i],n)
 n=unit(n);m=unit(m)
 q=(v[:,0]*side>=35)&(v[:,1]<-50)&(v[:,2]>=1200)&(v[:,2]<=1315)
 loc=np.where(q)[0]
 pts=v[q]
 ds,_,_=nn('Dress',pts);bs,_,_=nn('0972',pts)
 out=[]
 for i,pt,d,b in zip(loc,pts,ds,bs):
  sel=(g==i).any(1)
  adj=np.setdiff1d(np.unique(g[sel]),[i])
  ang=np.degrees(np.arccos(np.clip(n[sel]@n[sel].T,-1,1))).max()
  lap=(pt-v[adj].mean(0))@m[i]
  out.append([int(i),*pt.tolist(),float(norm(pt-d)),float(norm(pt-b)),float(lap),float(ang)])
 return np.array(out)
