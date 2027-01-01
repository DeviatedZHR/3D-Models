from pathlib import Path
import sys,numpy as np,json
H=Path(__file__).resolve().parents[1];Y=H.parent/'V53.11';T=H/'Temp'
sys.path.insert(0,str(Y.parent/'V53.5/Tools'))
import kit535 as k
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sf=np.load(Y.parent/'V53.5/Temp/shorts.npz')['f']
js=np.load(Y.parent/'V53.10/Temp/poseX.npz')['joints']
def center(f):return js[f,[10,19]].mean(0)
def sets(v,t,eps=.01):
 _,i=np.unique(np.round(v/eps).astype('i'),axis=0,return_inverse=True);i=i.ravel();a=i[t].ravel();b=i[t[:,[1,2,0]]].ravel()
 c=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(i.max()+1,i.max()+1)),directed=False)[1]
 return c[i]
def section(p,t,x):
 a=p[t].astype(float);a=a[(a[:,:,0].min(1)<x)&(a[:,:,0].max(1)>=x)]
 b=a[:,[1,2,0],:]
 sel=(a[:,:,0]<x)!=(b[:,:,0]<x)
 a=a[sel];b=b[sel]
 return (a+(b-a)*((x-a[:,0])/(b[:,0]-a[:,0]))[:,None])[:,1:].reshape(-1,2,2)

def getdata(tag):
 folder=(Y.parent/'V53.12/Temp' if tag=='Z1' else T)
 if tag in ['D','X']:
  ref=np.load(Y.parent/'V53.10/Temp'/('pose'+tag+'.npz'))
  v=ref['v'];f=ref['f'];ids=sets(v[0],f)
  labels={'D':{'Dinner':88,'Dcoat':1},'X':{'X':16}}[tag]
  geom={n:(v,f[(ids[f]==i).all(1)]) for n,i in labels.items()}
 else:
  P=np.load(folder/(tag+'.npy'),mmap_mode='r')
  coat=np.load(folder/(tag+'_coat.npz'))
  geom={'body':(P[:,len(k.v):len(k.v)+len(k.q)],k.T),'short':(P[:,len(k.v)+len(k.q):],sf),'dress':(P[:,:len(k.v)],k.F[(k.lab[k.F]=='Dress').all(1)]),'coat':(coat['p'],coat['f'])}
  if tag=='A1':
   ad=np.load(T/'A1_extra.npz')
   ids=ad['f'][0];idx=int(ad['waist_start'])
   geom['lining']=ad['p'][:,idx:],ids[(ids>=idx).all(1)]-idx
 return geom
def trim(v,t):
 v0=v[t]
 return t[((v0.min(axis=1)<[380,260,272])&(v0.max(axis=1)>[-380,-415,-169])).all(1)]
def cut(geom,f):
 out={}
 for n,(p,t) in geom.items():
  v=p[f]-center(f);q=trim(v,t[f] if t.ndim==3 else t)
  for x in ([76.3] if False else [76.3,45,60,90,105,-45,-60,-76.3,-90,-105]):
   out.setdefault('x'+str(x),{})[n]=section(v,q,x).round(3)
  if True:
   for z in [158,102,85,67,55,33.5,20,-10,-53,-92]:
    out.setdefault('z'+str(z),{})[n]=section(v[:,[2,0,1]],q,z).round(3)
 return out
def inter(segs,y,ax):
 a,b=segs[:,0],segs[:,1]
 m=(a[:,ax]<=y)!=(b[:,ax]<=y)
 delta=b[m]-a[m]
 return (a[m]+delta*((y-a[m,ax])/delta[:,ax])[:,None])[:,1-ax]
def metrics(q):
 x=q['x76.3'];A=x['X']if 'X'in x else np.concatenate([x[n] for n in (['Dinner']if 'Dinner'in x else ['body','short'])])
 def top(y):
  z=inter(A,y,0);z=z[(z>0)&(z<76)];return np.max(z)if len(z)else None
 def front(z):
  y=inter(A,z,1);y=y[(y<0)&(y>-126)];return np.min(y)if len(y)else None
 def back(seg,z):
  a=inter(seg,z,1);a=a[a>-25];return np.max(a) if len(a)else None
 def low(y):
  z=inter(A,y,0);z=z[(z>-180)&(z<-10)]
  return np.min(z)if len(z)else None
 return dict(upper=[top(y)for y in [-160,-140,-120,-105,-90,-80]],ab=[front(z)for z in [85,100,120,140]],back={n:[back(seg,z)for z in [158,102,55,33.5,20,-10,-53,-92]]for n,seg in x.items()},lower=[low(y)for y in [-125,-95,-74,-34,0]])
def encode(val):
 if isinstance(val,dict):return {k:encode(v)for k,v in val.items()}
 if isinstance(val,list):return list(map(encode,val))
 if isinstance(val,np.ndarray):return val.astype('d').round(2).tolist()
 if val is None:return None
 return round(float(val),2)
for tag in ([] if __name__!="__main__" else sys.argv[1:] or ['Z1','A1','X','D']):
 geom=getdata(tag);out={}
 for f in range(144,171):
  q=cut(geom,f)
  if f==160:
   mt=encode(metrics(q));print(tag,mt,flush=True)
  out[str(f)]=encode(q)
 data=dict(sections=out,stats=mt)
 (H/'Audit'/(tag+'sections.json')).write_text(json.dumps(data,separators=(',',':'),allow_nan=False),'utf8')
