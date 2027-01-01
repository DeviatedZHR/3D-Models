from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b16 import *
from shell14 import Graph,add
def unit(x):return x/np.linalg.norm(x)
def apply(s,o):
 co=o['0940'];dr=o['Dress'];fac=o['Facing']
 if fac.data.users>1:fac.data=fac.data.copy()
 me=fac.data
 lay=me.attributes['lay5311']
 v=np.load(prior/'Temp/C1_extra.npz')['p'][171,:429]
 pair=v[[178,179]]
 assert np.min(pair[:,0])>100
 gap=np.linalg.norm(np.abs(v[:,None])-np.abs(pair[None]),axis=-1).min(1)
 ids=[]
 for i in np.flatnonzero((gap<14)&(v[:,1]>10)):
  if lay.data[i].value>.00007:continue
  u=np.clip((gap[i]-1)/13,0.,1.)
  facweight=.16+.84*u*u*(3.-2.*u)
  lay.data[i].value*=float(facweight);ids.append(int(i))
 me.update();fac.update_tag()
 print('facing reduced',ids,flush=True)
 if co.data.users>1:co.data=co.data.copy()
 p=np.load(prior/'Temp/C1_coat.npz')['p'][171].astype('d');d=np.load(prior/'Temp/C1_dress.npz')['p'][171].astype('d')
 g=Graph('V53.16 · 开襟局部坐标随动')
 src=g.src(dr,-12,-3)
 def pt(i,j):
  a=g.node('FunctionNodeInputInt',-11,2-j*1.45)
  a.integer=i
  return g.sample(src,g.pos,a.outputs[0],-10,2-j*1.45)
 def sub(a,b,x,y):return g.vec('SUBTRACT',a,b,x,y)
 def addv(a,b,x,y):return g.vec('ADD',a,b,x,y)
 def norm(a,x,y):return g.vec('NORMALIZE',a,None,x,y)
 def cross(a,b,x,y):return g.vec('CROSS_PRODUCT',a,b,x,y)
 P,Q,R,S,T,U=[pt(i,j) for j,i in enumerate([45,504,58,88,103,95])]
 X=norm(sub(P,Q,-9,2),-8,2)
 h=addv(sub(R,T,-9,0),sub(S,T,-9,-2),-8,-1)
 Y=norm(cross(h,X,-7,0),-6,0);Z=cross(X,Y,-5,0)
 x=unit(d[45]-d[504]);z=unit(d[58]+d[88]-2*d[103]);y=unit(np.cross(z,x));z=np.cross(x,y)
 data=(p-d[95])@np.stack([x,y,z]).T
 def ramp(a,l,h):
  t=np.clip((a-l)/(h-l),0,1);return t*t*(3-2*t)
 amount=(1-ramp(abs(p[:,0]),13.8,31.5))*ramp(p[:,2],1220,1254)*(1-ramp(p[:,2],1301,1318))*(1-ramp(p[:,1],-98,-65))
 amount[502]=1.
 total=U
 for j,coord in enumerate([X,Y,Z]):
  key='KS16_opening_'+'xyz'[j];add(co.data,key,data[:,j]*.001)
  a=g.vec('SCALE',coord,g.attr(key,-4,3-j*1.6),-3,3-j*1.6)
  total=addv(total,a,-2+j,3-j*1.6)
 add(co.data,'KS16_opening_fit',amount)
 delta=sub(total,g.pos,1,2)
 g.end(co,g.vec('SCALE',delta,g.attr('KS16_opening_fit',1,0),2,2),True)
 co.data.update();co.update_tag()
 co['opening16']='共用白搭局部坐标系 · 保持开襟折边长度'
 fac['fit16']='原边渐薄，不新增面'
 print('closure affected',int(np.count_nonzero(amount)),flush=True)
