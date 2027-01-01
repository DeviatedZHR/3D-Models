from chestDiag import *
from scipy.optimize import least_squares
def rz(az=35,el=0):
 a,e=np.radians([az,el]);eye=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)]);r=np.array([np.cos(a),np.sin(a),0]);d=np.cross(r,eye)
 return np.stack([r,d,eye])
ctr=np.array([100,-90,1280])
def project(pts,x):
 az,el,scale,X,Y,k=x
 xy=(pts-ctr)@rz(az,el).T
 xy[:,:2]=xy[:,:2]*scale/(1-xy[:,2:3]*k/1000)+[X,Y]
 return xy
a,b=geo('0000');c,d=geo('Metal')
pts=np.vstack([a[[0,113,209,210,108]],c[[6947,5880,7669,7633]]])
xy=np.array([[276,206],[276,187],[305,161],[342,242],[348,257],[127,141],[121,40],[71,188],[32,222]])
x0=[24,-20,1.68,200,225,.75]
def err(x):
 return (project(pts,x)[:,:2]-xy).ravel()
res=least_squares(err,x0,loss='soft_l1',f_scale=3)
X=res.x
if __name__=='__main__':
 print(X,err(X).reshape(-1,2).round(1))
 v,g=geo('0940')
 for j in [274,279,281,317,273,271]:print(j,project(v[[j]],X).round(2))
def mark(X,suffix='tmp'):
 M=project(p,X)
 z,fi=draw(M-.5,f,labels,602,449)
 visible=shown(z)
 bg=np.array(Image.open(T/'refNeck/image.png').convert('RGB'))
 final=Image.fromarray((bg*.52+colors[visible]*.48).astype('u1'))
 d=ImageDraw.Draw(final)
 I=np.where((names[ids]=='0940'))[0]
 v,g=geo('0940');P=project(v,X)
 for i,(x,y,h)in enumerate(P):
  if not(142<x<276 and 117<y<285):continue
  if z.max(0)[int(y),int(x)]>h+4:continue
  d.ellipse([x-2,y-2,x+2,y+2],fill='red');d.text([x+1,y-4],str(i),fill='white')
 final.save(T/f'chestDiag{suffix}.png')
if __name__=='__main__':mark(X)
