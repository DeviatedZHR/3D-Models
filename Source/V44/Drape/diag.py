from base import *
import cv2,numba as nb
@nb.njit(cache=True)
def render(x,i,z,rgb,col,mode):
 for it in range(len(i)):
  a,b,c=x[i[it,0]],x[i[it,1]],x[i[it,2]]
  ab=b-a;ac=c-a
  d=ab[0]*ac[1]-ab[1]*ac[0]
  ny=ab[1]*ac[2]-ab[2]*ac[1];nz=ab[2]*ac[0]-ab[0]*ac[2]
  l=np.sqrt(d*d+ny*ny+nz*nz)
  if abs(d)<1e-6:continue
  light=.55+.39*abs((d-.24*ny+.39*nz)/l)
  if mode==1:light=.90
  for u in range(max(0,int(min(a[0],b[0],c[0]))),min(z.shape[1],int(max(a[0],b[0],c[0]))+1)):
   for v in range(max(0,int(min(a[1],b[1],c[1]))),min(z.shape[0],int(max(a[1],b[1],c[1]))+1)):
    k=((u-a[0])*ac[1]-(v-a[1])*ac[0])/d;t=((v-a[1])*ab[0]-(u-a[0])*ab[1])/d
    if min(k,t,1-k-t)<-1e-5:continue
    h=a[2]+k*ab[2]+t*ac[2]
    if h<z[v,u]:continue
    z[v,u]=h
    for m in range(3):
     rgb[v,u,m]=int(min(255,col[0,m]*light))
    if mode==4:
     for m in range(3):
      rgb[v,u,m]=int(col[it,m])
    if mode==1:
     if d>0:rgb[v,u,0]=245;rgb[v,u,1]=80;rgb[v,u,2]=80
     if min(k,t,1-k-t)<.035:rgb[v,u,:]=25
    if mode==2:
     rgb[v,u,0]=(ny/l*.5+.5)*255;rgb[v,u,1]=(nz/l*.5+.5)*255;rgb[v,u,2]=(d/l*.5+.5)*255
    if mode==3:rgb[v,u,:]=min(255,max(0,round(100+h*.3)))
def shot(f,fix={},ang=.4,el=.4,size=374,mode=0,nlist=None,cut=.83):
 z=np.ones((size,size))*-1e4
 rgb=np.full((size,size,3),37,'uint8')
 mats={940:[44,78,169],944:[70,61,91],946:[246,245,255],849:[212,170,151],850:[120,87,95],848:[248,200,192],844:[248,200,192],938:[60,100,192],939:[60,100,192],941:[30,60,143],942:[30,60,143],951:[240,221,170],952:[230,234,246],953:[201,213,230]}
 for n in nlist or mats:
  if fix=='nofit':x=loc(f,n,N[f'{f}-{n}'])
  else:x=loc(f,n,A[n][F[f]]+(fix['Game_%04d'%n][F[f]] if 'Game_%04d'%n in fix else 0))
  a,b,c=(x-[0,-.126,.92]).T
  u=a*np.cos(ang)+b*np.sin(ang);w=a*np.sin(ang)-b*np.cos(ang)
  A1=np.stack((u, w*np.sin(el)-c*np.cos(el),w*np.cos(el)+c*np.sin(el)),1)*(size/cut)+[size/2,size/2,0]
  tint=np.array([mats[n]],"f")
  if mode==4:
   W=M['w'+str(n)];G=M['g'+str(n)]
   w=W[:,:,1]
   a=np.zeros((len(w),3))
   for j,g in enumerate(G):
    i=0 if 'Drape' in g else (1 if 'Thigh' in g else 2)
    a[:,i]+=(w*(W[:,:,0]==j)).sum(1)
   tint=(35.+a[I[n]].mean(1)*217).astype("f")
  render(A1,I[n],z,rgb,tint,mode)
 return rgb
def write(file,arr):
 cv2.imwrite(str(file),np.vstack([np.hstack(row) for row in arr])[:,:,::-1])
if __name__=='__main__':
 write(S/'first.png',[[shot(f,fix,ang,el,362,mode,nlist)for fix,ang,el,mode,nlist in [({},.3,.5,0,None),({},.95,.56,1,[946]),({},.38,.42,0,[849,944,946]),('nofit',.4,.4,0,[849,944,946])]]for f in (1058,1065)])
