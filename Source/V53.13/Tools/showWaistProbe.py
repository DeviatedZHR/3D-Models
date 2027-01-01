"""Coverage on evaluated meshes in Blender. Measures body coverage, not material opacity."""
from pathlib import Path
import sys,math,json,numpy as np,time
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.5/Tools'))
import kit535 as k
T=R/'Temp';A=R/'Audit'
angles=np.array([(az,el)for el in (-20,-35,-50)for az in range(-180,180,15)])
az,el=np.radians(angles).T
dirs=np.c_[np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)]
PC=len(k.v);SC=PC+len(k.q)
bfaces=k.T+PC;short=np.load(k.U/'shorts.npz')['f']+SC
trtime=np.load(k.H/'Temp/trisS1.npy',mmap_mode='r')
visible=~np.isin(k.fl,['0972','0973','0940','0012'])
def tree(p,f):
 return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def shoulder(p,cf):
 b=tree(p,bfaces);co=tree(p,k.F[k.fl=='0937'])
 sh=tree(p,np.vstack([k.F[np.isin(k.fl,['0938','0939','0943'])],cf]))
 a=[];ix=[];no=[]
 for side in [-1,1]:
  for x in range(80,156):
   for y in range(-75,76):
    pt,n,i,_=b.ray_cast((side*x,y,1600.),(0.,0.,-1.))
    if pt is None or pt.z<=1315.:continue
    if n.z<0:n=-n
    l0=co.ray_cast(pt,(0.,0.,1.))[3]
    l1=co.ray_cast(pt,n)[3]
    if l0 is None or l1 is None:continue
    if sh.ray_cast(pt,(0.,0.,1.),l0-.001)[3] is not None:continue
    if sh.ray_cast(pt,n,l1-.001)[3] is not None:continue
    a.append(list(pt));ix.append(i);no.append(list(n))
 f=bfaces[ix];aa,bb,cc=p[f].transpose(1,0,2)
 mat=np.stack([aa-cc,bb-cc,np.array(no)],axis=2)
 uv=(np.linalg.inv(mat)@(np.asarray(a)-cc)[:,:,None])[:,:2,0]
 return f,np.c_[uv,1.-uv.sum(1)]
def run(tag):
 start=time.monotonic()
 folder=(R.parent/'V53.12/Temp')if tag=='Z1'else T
 w=np.load(folder/(tag+'.npy'),mmap_mode='r')
 d=np.load(folder/(tag+'_coat.npz'));coat,cf=d['p'],d['f']
 ex=np.load(folder/(tag+'_extra.npz'));ep,ef=ex['p'],ex['f']
 def frame(i):
  p=np.vstack([w[i],coat[i],ep[i]])
  tri=trtime[i]if 0<i<171 else k.F
  if 0<i<171:assert np.all(k.lab[tri[:,0]]==k.fl)
  ct=cf[i][np.any(cf[i],axis=1)]+len(w[i])
  return p,np.vstack([tri[visible],ct,bfaces,short,ef[i]+len(w[i])+len(coat[i])]),ct

 p0=frame(0)[0]
 allp=p0[bfaces].mean(1)
 idx=np.flatnonzero((abs(allp[:,0])<177)&(allp[:,2]>=940)&(allp[:,2]<=1240))
 ff=bfaces[idx]
 out={}
 for i in [160,159,150,140,0,170,156,162,163,165,171]:
  p,f,_=frame(i);b=tree(p,f)
  a,h,c=p[ff].transpose(1,0,2)
  norm=k.unit(np.cross(h-a,c-a));pos=(a+h+c)/3.
  start=(pos+norm*.025).tolist()
  for el in (-20,-35,-50):
   s=[]
   for dr in dirs[angles[:,1]==el]:
    r=np.array([j for j in np.flatnonzero((norm@dr)>1e-6)if b.ray_cast(start[j],dr)[0] is None],int)
    if len(r):s.extend(idx[r].tolist())
   ix=np.unique(s).astype(int)
   pts=allp[ix]
   vv=(bfaces[ix]-PC).tolist();out[str((i,el))]=vv
   if len(s):
    print(i,el,len(ix),'min',pts.min(0).round(1),'max',pts.max(0).round(1),'vertzmax',p0[bfaces[ix],2].max(),flush=True)
   else: print(i,el,'0',flush=True)
 (T/('showWaistProbe'+tag+'.json')).write_text(json.dumps(out))
run('Z1')