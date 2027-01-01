import numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; R=D.parents[1]; P0=R/'V52.1'
sys.path.insert(0,str(D.parent/'Body'));from make import warp
a=np.load(P0/'White/white.npz')
p=a['Dress_p'].astype(float)*1000;f=a['Dress_f'].copy()
loops=np.load(P0/'White/seams.npz')
T=np.load(R/'V51.1/Temp/tri.npz')
K=np.load(P0/'Shoulder/S2.npz')
G={int(k[-4:]):K[k].astype(float)*1000 for k in K.files}
top={int(k):T[k] for k in T.files if k.isnumeric()}
outer=np.load(P0/'Tailor/outer.npz');G[940]=outer['coat'].astype(float)*1000
def sm(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def ybody(t,x,y,z):
 sign=np.sign(y)
 pt=t.ray_cast((x,sign*210,z),(0.,-sign,0.))[0]
 return pt[1] if pt is not None else np.nan
def reroute(ids,flip=False):
 i,j,k,m,n=ids
 rows=np.flatnonzero(np.all(np.isin(f,ids),1))
 assert len(rows)==3
 f[rows]=np.array([(i,j,n),(j,k,n),(k,m,n)])[:,::-1 if flip else 1]
reroute((2486,2458,2432,2442,2443));reroute((962,961,982,976,975),True)
# Monotone front construction. Cut the double-back of the former decorative facing.
v=p.copy()
def pair(i,j,x,z):
 v[i,[0,2]]=[x,z];v[j,[0,2]]=[-x,z]
for i,j,x,z in [(2566,863,83.8,1305.9),(2487,941,78.95,1316.65),(2486,1017,73.85,1326.7),
 (2458,961,70.52,1332.7),(2432,982,67.55,1337.8),(2442,976,64.5,1342.7),
 (2352,1029,59.67,1350.1),(2253,1080,54.05,1358.1),(2178,1122,49.35,1364.6),
 (2114,1157,45.5,1371.5),(2105,1160,44.85,1374.2),
 (2443,975,61.2,1338.5),(2350,1032,55.65,1340.55),(2299,1054,60.7,1330.6),
 (2349,1033,54.2,1349.7),(2249,1081,47.72,1352.4),(2237,1087,50.05,1357.95),
 (2183,1117,44.6,1361.15),(2158,1132,45.6,1365.35),(2081,1175,41.2,1368.9),
 (2192,1114,46,1343.3),(2044,1201,37.35,1354.48),(2095,1167,42.85,1373.3),
 (2100,1165,38.9,1366.2),(2070,1184,38.8,1361.3)]:
 pair(i,j,x,z)
v[962,[0,2]]=[-72.27,1329.6]
def norm(v):return np.linalg.norm(v,axis=-1)
def run(name):
 body=np.load(D.parent/'Body'/(name+'.npz'))['Game_0972'].astype(float)*1000
 t=tree(body,top[972])
 q=warp(v.copy(),name)if name!='F1' else v.copy()
 # Apply desired cloth stand-off in the body frame on the two halter panels only.
 for i,(x,y,z)in enumerate(q):
  if z<1180 or z>1382:continue
  X=abs(x)
  if y>0:
   weight=sm(z,1270,1314)*sm(y,30,57)*sm(z,1387,1376)
   if not weight:continue
   margin=3.08+sm(z,1349,1374)*1.72 - sm(z,1349,1361)*sm(z,1374,1367)*sm(X,24,34)*.55
  else:
   weight=sm(z,1173,1222)*sm(-y,25,46)*sm(z,1376,1364)
   if not weight:continue
   edge=sm(z,1268,1326)
   margin=7.64+sm(z,1254,1180)*7.7+sm(X,43,85)*2.55
   margin=(1-edge)*margin+edge*(3.8+sm(z,1345,1371)*2.0)
  target=ybody(t,x,y,z)
  if np.isfinite(target):q[i,1]=y+weight*(target+np.sign(y)*margin-y)
 return q

from collections import Counter
directed=Counter(map(tuple,np.stack([f.ravel(),np.roll(f,-1,axis=1).ravel()],1)))
assert max(directed.values())==1
e={(i,j)for i,j in directed if (j,i)not in directed}
for k in loops.files:
 L=loops[k]
 for i,j in zip(L,np.roll(L,-1)):
  if k.startswith('rim'):e.remove((i,j))
  else:assert directed[i,j]==directed[j,i]==1
assert not e
def validate(name,q):
 path=D.parent/'Shoulder'/(name+'.npz')
 objs=G.copy()
 if path.exists():
  with np.load(path) as w:
   objs.update({int(k[-4:]):w[k].astype(float)*1000 for k in w.files if k.startswith('Game_')})
 objs[972]=np.load(D.parent/'Body'/(name+'.npz'))['Game_0972'].astype(float)*1000
 skip={944,945,946,947,951,975}
 pairs={i:(objs[i],top[i]) for i in objs if i not in skip}
 for k in ['Turn','Middle','Cascade']:pairs[k]=(outer[k+'_p'].astype(float)*1000,outer[k+'_f'])
 q=(q*.001).astype('f').astype(float)*1000
 s=tree(q,f)
 tests={};ratios={}
 def angles(p):
  u,v,w=p[f].transpose(1,0,2);n=np.cross(v-u,w-u);return n/np.maximum(norm(n)[:,None],1e-12),.5*norm(n)
 n,area=angles(q)
 # Adjacent geometric folds, measured after projection in the upper chest.
 i=np.where((q[f][:,:,0].mean(1).__abs__()>30)&(q[f][:,:,1].mean(1)<-28)&(q[f][:,:,2].mean(1)>1305)&(q[f][:,:,2].mean(1)<1371)&(n[:,1]>=-.02))[0]
 if len(i):print('checkfold',i.tolist(),f[i].tolist())
 print(name,'minarea',round(float(area.min()),3))
 for k in ['self']+list(pairs):
  t=tree(*pairs[k]) if k!='self' else s
  hits=[(a,b)for a,b in s.overlap(t) if k!='self' or (a<b and not set(f[a])&set(f[b]))]
  if len(hits):
   tests[str(k)]=len(hits)
   print(name,k,len(hits),f[np.unique([a for a,b in hits])[:8]].tolist(),q[f[np.unique([a for a,b in hits])]].mean((0,1)).round(2))
  if k==972:
   dist=np.array([t.find_nearest(v.tolist())[3] for v in q])
   ratios.update({'body_min_mm':float(dist.min()),'back_edge_mm':[float(dist[i])for i in [2067,1187,2126,1129,2007,1236]],'front_edge_mm':[float(dist[i])for i in [2487,2486,2458,2432,2442,2352,2253,2178,2114]]})
 print('min clearance',round(ratios['body_min_mm'],3),'front',np.round(ratios['front_edge_mm'],2),'rear',np.round(ratios['back_edge_mm'],2))
 return dict(tests=len(pairs)+1,intersections=tests,min_area_mm2=float(area.min()),**ratios)
def generate(name):
 q=run(name);res=validate(name,q)
 print(name,'body unchanged below 1166', np.max(norm(q[p[:,2]<1166]-p[p[:,2]<1166])))
 if not res['intersections']:
  theta=np.arctan2(q[:,0],-q[:,1]-20)
  uv=np.column_stack([(theta+np.pi)/(2*np.pi),(q[:,2]-772)/645])
  dst=D/(name+'.npz')
  np.savez_compressed(dst,Dress_p=(q*.001).astype('<f4'),Dress_f=f.astype('<i4'),Dress_uv=uv.astype('<f4'))
  res['sha256']=hashlib.sha256(dst.read_bytes()).hexdigest()
  (D/(name+'.json')).write_text(json.dumps(res,indent=2),'utf8')
if __name__=='__main__':
 for k in ('F1','F2','F3'):generate(k)

