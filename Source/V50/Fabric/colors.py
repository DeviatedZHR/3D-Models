from pathlib import Path
import sys
sys.path.insert(0,'V49/Physics/Engine')
from skin import *
import cv2 as cv
uv=V[:,12:20].view('<f4')
im=cv.imread('V50/Fabric/source.png',-1)
print(im.shape, im.dtype)
img=cv.resize(im[:,:,:3],(1200,1200),interpolation=cv.INTER_AREA)
img2=img.copy()
for i,s in enumerate(meta['draw']):
 if s['slot'] in (10,11,12,13,15,19,54):
  t=tri(pr[i]['indices']).reshape(-1,3)
  pix=np.round((uv[t]*[1,-1]+[0,1])*4096-.5).astype(np.int32)
  ma=np.zeros((4096,4096),np.uint8)
  for a in pix:cv.fillConvexPoly(ma,a,255)
  if s['slot']==54:continue
  st=im[ma>0,:3][:,::-1]
  print(i,len(st),np.round(np.percentile(st,[1,10,25,50,75,90,95,98,99],axis=0)).T.astype(int))
  cc,l,st,c=cv.connectedComponentsWithStats(ma)
  for k in np.argsort(st[1:,-1])[::-1][:8]+1:
   if st[k,-1]<10000:continue
   x,y,w,h,n=st[k];b=im[y:y+h,x:x+w,:3][l[y:y+h,x:x+w]==k][:,::-1]
   print(i,k,x,y,w,h,n,np.round(np.percentile(b,[10,50,90],axis=0)).astype(int).tolist())
   x1,y1=(np.array(c[k])*.293).astype(int);cv.putText(img,str(i)+'-'+str(k),(x1-34,y1),0,.67,(0,255,122),1,cv.LINE_AA)
  cv.drawContours(img,cv.findContours(cv.resize(ma,(1200,1200),interpolation=cv.INTER_NEAREST),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0],-1,(0,233,123),1)
cv.imwrite('V50/Fabric/map.png',img)
