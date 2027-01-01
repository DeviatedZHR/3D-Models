"""V52.16. One local field shared by split bands, collar and skin. Units mm."""
from core16 import activate,rigof
import numpy as np
from sleeve12 import spin,mesh,points
from sleeve13 import coords
def sm(u):
 u=np.clip(u,0,1)
 return u*u*(3-2*u)
def update(o,d):
 m=o.data;sk=m.shape_keys
 keep=np.linalg.norm(d,axis=1)>1.e-6
 if not keep.any():return 0
 def put(ar):
  p=coords(ar);p[keep]+=d[keep]
  ar.foreach_set('co',np.ascontiguousarray(p*.001,'f').ravel())
 if sk:
  for key in sk.key_blocks:
   put(key.data)
   if key.name.startswith('V5215 · 肩峰展臂 '):
    sign=1. if key.name.endswith('L') else -1.
    orig=coords(m.vertices)
    release=sm((sign*orig[:,0]-51)/41.)
    v=coords(key.data)-d*release[:,None]
    key.data.foreach_set('co',np.ascontiguousarray(v*.001,'f').ravel())
  sk.update_tag()
 put(m.vertices);m.update();o.update_tag()
 return int(keep.sum())
def stand(p,k):
 x,y,z=p.T;u=abs(x);q=k=='C3'
 # Raise the inner slope preferentially. Keep the nape underneath the hair and the neckline centred.
 h=sm((z-1305)/74)*sm((1460-z)/42)*sm((91-abs(y-3))/43)
 hump=(10.65 if q else 8.6)*sm((145-u)/75)
 collar=(16.1 if q else 4.0)*sm((85-u)/41)
 lift=(hump+(collar-hump)*sm((80-u)/38))*h
 taper=sm((z-1298)/58)*sm((1401-z)/35)*sm((u-94)/45)*sm((218-u)/58)*sm((92-abs(y))/36)
 dx=-(2.9 if q else 2.3)*np.sign(x)*taper
 trim=sm((z-1374)/32)*sm((1463-z)/25)*sm((69-u)/24)*sm((85-abs(y))/32)
 dx-=x*(.132 if q else .024)*trim
 back=1.-sm((y+13.)/29.)*sm((u-50)/32)
 return np.column_stack([dx,-(y-9.)*(.029 if q else .008)*trim,lift])*back[:,None]
def fold(sc,ob,k):
 # Keep fold in front of the sleeve until the projected edges meet. Release
 # with the existing lowering driver and the independent wave-side driver.
 activate(sc,171)
 o=ob['0940'];sk=o.data.shape_keys;p=points(mesh(o));r=spin(rigof(sc),o)
 goal=p.copy()
 for sg,seq in [(1,[350,356,357,358,360,366,365,2346]),(-1,[476,475,479,477,486,1671,907,1672])]:
  for j,(a,b,c) in zip(seq,[(111,-65,1203),(138,-37,1203),(112,-60,1179),(135,-36,1179),(111,-55,1160),(127,-32,1159),(111.3,-52,1145),(117,-28,1145)]):
   assert not o.data.attributes['pin50_2'].data[j].value
   goal[j]=[sg*a,b,c]
 for j,g in [(481,(-112,-56,1165)),(482,(-131,-33,1166))]:
  goal[j]=g
 d=goal-p;sel=np.linalg.norm(d,axis=1)>.0001
 delta=np.einsum('ijk,ik->ij',np.linalg.inv(r[sel]),d[sel])
 for key in ('V523_RelaxFit','529 · 左臂保留垂放'):
  ar=sk.key_blocks[key].data;v=coords(ar)
  v[sel]+=delta*((p[sel,0]>0)[:,None] if key.startswith('529')else 1.)
  ar.foreach_set('co',np.ascontiguousarray(v*.001,'f').ravel())
 sk.update_tag();o.update_tag();activate(sc,0)
 return dict(moved=np.flatnonzero(sel).tolist(),max_mm=float(np.linalg.norm(delta,axis=1).max()))
def apply(sc,ob,k):
 activate(sc,0);r={}
 if k!='C1':
  for n in ('0972','Dress','0937','0938','0939','0940','0943','0974','0000','0954','0958'):
   o=ob[n];p=coords(o.data.vertices)
   d=stand(p,k)
   if n in ('0954','0958'):
    a=p.mean(0);b=(p+d).mean(0);U,_,Vt=np.linalg.svd((p-a).T@(p+d-b))
    d=(p-a)@(U@Vt)+b-p
   r[n]=update(o,d)
 r['fold']=fold(sc,ob,k)
 return r
