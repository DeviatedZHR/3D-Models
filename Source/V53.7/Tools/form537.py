from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1];temp=root/'Temp';audit=root/'Audit';review=root/'Review'
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53.6/Tools')]
from ctx536 import *
w=np.load(U6/'film.npy',mmap_mode='r');P=w[0,:pc].astype('d')
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def curve(h,x,y):
 # C1 cubic Hermite easing with monotone limited tangents.
 X=np.array(x,dtype='d');Y=np.array(y,dtype='d');j=np.clip(np.searchsorted(X,h)-1,0,len(X)-2)
 d=np.diff(Y)/np.diff(X);s=np.zeros_like(X);s[1:-1]=np.where(d[1:]*d[:-1]>0,np.sign(d[1:])*np.minimum((abs(d[1:])+abs(d[:-1]))*.5,2*np.minimum(abs(d[:-1]),abs(d[1:]))),0.)
 dx=X[j+1]-X[j];u=np.clip((h-X[j])/dx,0,1)
 return Y[j]+(Y[j+1]-Y[j])*u*u*(3-2*u)+dx*u*(1-u)*((1-u)*s[j]-u*s[j+1])
def mini(p):
 x,y,z=p.T
 t=sm(-y,40,126)*sm(abs(x),125,63)*sm(z,1150,1240)*sm(z,1340,1270)
 return np.c_[-.012*x*t,5.5*t,z*0]
def pattern(ver):
 d=P*0
 red=ver=='V3'
 for n in ('Dress','0940','0937','0943','0953','0948','0949','0950','Metal','Pin','Seat','0958','Cascade','0952'):
  i=k.lab==n;q=P[i];X,y,z=q.T;x=abs(X);a=-y
  aa=sm(a,40,122)
  ax=sm(x,142,110)
  if n=='Dress':
   mid=curve(z,[1110,1150,1195,1210,1230,1265,1290,1315,1337,1363],[0,4,9,10,8.7,9.6,8.2,6.,2.,0])
   atten=curve(x,[0,22,48,60,75,95,109],[1.22,1.16,.94,.66,.55,.29,0])
   val=mid*atten*aa*(1.-.98*sm(z,1261,1291)*sm(z,1346,1320)*sm(x,12,32))*(1.-.32*sm(z,1235,1210)*sm(z,1185,1205))
   d[i,1]=val
  elif n in ('0940','0937','0943','0953','Cascade','0952'):
   center=curve(z,[1110,1150,1195,1215,1245,1265,1293,1313,1329,1353,1373],[0,5,12,15,15,15,10,7,4,1,0])
   side=curve(z,[1110,1150,1180,1200,1220,1245,1265,1288,1305,1327,1353,1365],[0,2.5,6,7.5,10,16,17,15,10,6,1,0])
   if ver=='V1':
    val=(center*.69+side*.22*sm(x,50,114))*ax*aa
   else:
    blend=curve(x,[0,35,54,73,91,108,121,138],[.01,0,.06,.36,.76,1,.88,.2])
    val=(center+side*blend)*aa*sm(x,146,117)
    if n=='0940':
     # Distribute side-front rows toward the armhole, preserve the folded centre seam.
     gate=sm(x,28,69)*sm(x,123,94)*sm(a,78,133)*sm(z,1146,1212)*sm(z,1320,1277)
     d[i,0]=-np.sign(X)*2.25*gate
     d[i,2]=gate*curve(z,[1180,1222,1247,1265,1287,1320],[0,-1.3,-1.,1.5,1.,0])
   val*=1.-.65*sm(z,1263,1297)*sm(z,1330,1314)
   edge=sm(x,10,44)
   val*= (.40+.60*edge)*sm(x,133,97)*sm(z,1330,1280)*(.40+.60*sm(z,1190,1245)) 
   val*= (.88+.12*sm(x,70,90))
   if n in ('0937','0943'):val*=sm(x,114,65)
   if n=='0940':d[i,0:3:2]*=(sm(x,120,89)*sm(z,1190,1240)*.5)[:,None]
   if n=='0953':val*=.92
   d[i,1]=val
  elif n in ('Metal','Pin','Seat'):
   d[i,1]=5.5 if ver=='V1' else 8.5
  elif n in ('0948','0949','0950'):
   d[i,1]=curve(z,[1090,1150,1205,1250,1285,1315,1340],[0,4,9,12,10,8.5,8.5])*(.65 if ver=='V1' else 1)
  if red:
   if n in ('Metal','Pin','Seat'):d[i,1]+=1.95
   elif n in ('0948','0949','0950'):d[i,1]+=curve(z,[1100,1200,1250,1315,1340],[0,3,5.5,1.95,1.95])
   elif n not in ("0937","0943","0958"):d[i]+=mini(q)*sm(z,1310,1275)[:,None]
 if ver=='V2':
  u=P[k.lab=='0940'][1696]
  d[(k.lab=='0940')&(np.linalg.norm(P-u,axis=1)<.025),1]-=.72
 return d
def apply(sc,oo,ver):
 from sleeve536b import key
 d=pattern(ver)
 for n,o in oo.items():
  off=d[k.lab==n]
  if n=='0972' and ver=='V3':off=mini(w[0,pc:scut].astype(float))
  if not len(off) or abs(off).max()<1e-6:continue
  assert len(off)==len(o.data.vertices),n
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  m=key(o,off);m.name='V53.7 · '+ver+(' / 内搭胸前省量' if n=='Dress' else ' / 蓝衣前裁片' if n=='0940' else ' / 局部适配')
  m.slider_max=1.0
 for o in sc.objects:
  if o.get('surface53') and o.get('id524')=='0943':
   m=key(o,d[k.lab=='0943']);m.name='V537 · 联动折边'
 if ver in ('V2','V3'):
  import repan537
  repan537.repan(oo['0940'],P[k.lab=='0940'])
 sc['variant537']=ver
