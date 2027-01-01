from pathlib import Path
import numpy as np,sys,json
from PIL import Image,ImageDraw,ImageFont
from numba import njit
R=Path(__file__).resolve().parents[1];T=R/'Temp';G=np.load(T/'id541data.npz')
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
 np.savez(T/f'id541{n}.npz',z=z,faces=fi,visible=vis,matrix=M,ctr=ctr,width=width,az=az,el=el,labels=np.array(main),sha=G['sha'])
 Image.fromarray(colors[vis]).save(T/f'id541{n}.png')
 print(n,[(main[i],np.count_nonzero(vis==i))for i in range(10)],flush=True)
if __name__=='__main__':
 save('opening',39,40,(0,-30,1350),443,1000,734)
 save('shoulder',-38,40,(0,-42,1329),420,1000,734)
 save('ref',38,40,(0,-30,1350),443,1000,734)
