from pathlib import Path
import runpy,bpy,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;b=p.parents[1]/'v35';D=np.load(b/'final.npz');N=json.loads((b/'final.json').read_text('utf8'))['names'];C=N[2];S=N[1][4]
def tree(n,V):return BVHTree.FromPolygons(V[n].tolist(),D[n+'_F'].tolist(),all_triangles=True)
def evalskin():
 bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.data
 return np.array([ev.matrix_world@v.co for v in me.vertices])*1000.
def ss(v):
 x=np.clip(v,0.,1.);return x*x*(3-2*x)
def delta():
 a=np.arange(56)*np.pi/28;co=np.cos(a);sn=np.sin(a)
 P=np.load(p/'body.npz')['E'].reshape(12,56,3)
 d=np.zeros_like(P)
 X=abs(P[:,:,0])
 def row(q):return np.array(q)[:,None]
 d[:,:,1]=-ss(co/.52)[None,:]*row([36,28.4,20.8,22.6,17.5,14,13,7.,0,0,0,0])*(1-ss((X-43)/47)*.98)
 d[:,:,1]+=ss(-co/.47)[None,:]*row([1.,1.,2.,8.,14.,14.,12.,7.,0.,0,0,0])*(1.-ss((X-37)/46))
 d[:,:,0]=row([0.,0,0,0,0,0,0,1.2,0.,0,0,0])*sn
 d[:,:,1]+=row([.6,2.75,1.8,0,0,0,0,0,0,0,0,0])*np.exp(-(X/21.)**2)*ss(co/.3)[None,:]
 return d.reshape(-1,3)
def check(base,dump=False):
 trees={n:tree(n,base)for n in [S]+[C[i]for i in (3,4,5,6,10,11,12,13,14,15)]+[N[1][1],N[0][0],N[0][1]]}
 pairs={}
 for a in [S,C[10],C[12]]:
  for bb in trees:
   if bb==a:continue
   x=trees[a].overlap(trees[bb])
   if x:
    q=base[a][D[a+'_F'][np.array(x)[:,0]]].mean(1)
    pairs[a+':'+bb]=len(x)
    if dump:print(a,bb,len(x),q.min(0).round(1),q.max(0).round(1))
 for a in [C[10],C[12]]:
  V=base[a];F=D[a+'_F'];x=[(i,j) for i,j in trees[a].overlap(trees[a]) if i<j and not set(F[i])&set(F[j])and np.min(np.linalg.norm(V[F[i],None]-V[F[j]],axis=2))>.0002]
  if x:pairs[a+'self']=len(x)
 P=base[C[12]];dd=np.array([trees[S].find_nearest(x)[3] for x in P]);stats={};P=D[C[12]]
 for title,sel in [('neck',P[:,2]>1390),('opening',P[:,2]>1400),('panel',(P[:,2]<1378)&(P[:,1]<-42)&(abs(P[:,0])<65)),('back',(P[:,2]<1380)&(P[:,1]>61)&(abs(P[:,0])<63))]:
  stats[title]=np.percentile(dd[sel],[0,10,50,90,100]).round(3).tolist()
 print('dist',stats,'pairs',pairs,flush=True)
 return dict(stats=stats,pairs=pairs)
def adjust(V):
 t=tree(S,V);out={}
 for n in (C[10],C[12]):
  A=V[n].copy()
  for i,(x,y,z)in enumerate(A):
   if z<1335:continue
   r=np.hypot(x,y-10);r0=t.ray_cast((0,10,z),(x,y-10,0),200)[3]
   if r0 is None:continue
   f=ss((z-1308)/73.)*(1-ss((r-78)/35))
   h=r-r0
   tgt=1.35+.094*h + .42*max(h-10.,0.)*ss((y-14.)/25.)
   dr=(h-tgt)*f
   A[i,:2]-=np.array([x,y-10])*dr/r
  out[n]=A
 return out
if __name__=='__main__':
 bpy.ops.wm.open_mainfile(filepath=str(b/'master.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda u:u.name);bpy.context.window.scene=s
 o=s.objects[S];K=o.shape_key_add(name='36 · 领口与胸前内搭贴合',from_mix=False);K.value=1.
 P=np.load(p/'body.npz')['P'];V={n:D[n] for n in D.files if not n.endswith('_F')}
 base=check(V)
 def run():
  diff=delta()
  K.data.foreach_set('co',np.ascontiguousarray((P+diff)*.001,'f').ravel());o.data.shape_keys.update_tag();V[S]=evalskin()
  V.update(adjust(V))
  final=check(V,True)
  np.savez(p/'cand.npz',skin=diff,front=V[C[12]],dec=V[C[10]],ev=V[S])
  (p/'cand.json').write_text(json.dumps(dict(origin=base,final=final),ensure_ascii=False,indent=1),'utf8')
 run()
