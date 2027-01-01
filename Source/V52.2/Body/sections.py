"""Static sections, Blender world space in mm. No pose or cache dependencies."""
from pathlib import Path
import numpy as np,json,sys
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from make import *
def cut(p,f,h,axis=2):
 v=p[f];low=v[:,:,axis]<h;v=v[low.any(axis=1)&~low.all(axis=1)]
 a=v.reshape(-1,3);b=v[:,[1,2,0]].reshape(-1,3)
 k=(a[:,axis]<h)!=(b[:,axis]<h)
 a=a[k];b=b[k]
 return (a+(b-a)*((h-a[:,axis])/(b[:,axis]-a[:,axis]))[:,None]).reshape(-1,2,3)
def line(L,x,axis=0,target=1):
 a,b=L[:,0],L[:,1];sel=(a[:,axis]<x)!=(b[:,axis]<x);a,b=a[sel],b[sel];return np.sort(a[:,target]+(b[:,target]-a[:,target])*((x-a[:,axis])/(b[:,axis]-a[:,axis])))
def r(x):return round(float(x),4)
def vol(p):a,b,c=p[F].transpose(1,0,2);return abs(float(np.sum(np.cross(a,b)*c))/6.)
coat=np.load(root/'V52.1/Tailor/outer.npz')['coat'].astype(float)*1000
g=np.load(root/'V51.2/Body/body-E2.npz')['guide_mm']
c=cut(coat,np.load(faces)['0940'],1260)
env=dict()
profiles={}
for name in ['F1','F2','F3']:
 p=np.load(D/(name+'.npz'))['Game_0972'].astype(float)*1000
 s=profiles[name]=dict()
 a=cut(p,F,1260)
 s['chest_Y_at_X35_Z1260']=r(line(a,35)[0])
 s['chest_to_0940_along_Y_at_X35_Z1260']=r(line(a,35)[0]-line(c,35)[0])
 shoulder=cut(p,F,g[37,1],1)
 s['cap_at_Y18_X135']=r(line(shoulder,135,0,2)[-1])
 s['cap_at_Y18_X100']=r(line(shoulder,100,0,2)[-1])
 for z in [1300,1340]:
  b=cut(p,F,z)
  center=.5*(line(b,+1)[-1]+line(b,-1)[-1])
  side=.5*(line(b,+40)[-1]+line(b,-40)[-1])
  s[f'back_Y_at_Z{z}']={'center':r(center),'side40':r(side),'center_minus_side':r(center-side)}
 for x in [50,55,60,65,70,75,80,85,90,95,100,105]:
  l=cut(p,F,x,0);crest=-32.2+.453*(x-49.)
  q=[r(line(l,crest+offset,1,2)[-1])for offset in [-10.,0.,10.]]
  s[f'clavicle_at_X{x}']={'y':r(crest),'z':q,'sagitta_10':r(q[1]-.5*(q[0]+q[2]))}
  if x in [50,55]:
   y=g[4,1]-40+(x-50)
   q=[r(line(l,y+offset,1,2)[-1])for offset in [-10.,0.,10.]]
   s[f'reference_clavicle_at_X{x}']={'y':r(y),'z':q,'sagitta_10':r(q[1]-.5*(q[0]+q[2]))}
 s['volume_change_pct']=r(100*(vol(p)/vol(P)-1))
 s['protected']={'z_min':1174,'z_max':1390,'x_abs_max':168}
 assert not np.any(p[(P[:,2]<=1174.)|(P[:,2]>=1390.)|(abs(P[:,0])>=168.)]!=P[(P[:,2]<=1174.)|(P[:,2]>=1390.)|(abs(P[:,0])>=168.)])
 print(name,{k:v for k,v in s.items()if 'clavicle'not in k or k.endswith('X70')or k.endswith('X55')})
(D/'sections.json').write_text(json.dumps(profiles,indent=2),'utf8')
