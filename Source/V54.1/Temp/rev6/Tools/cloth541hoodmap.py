"""Relocate only the new dyed cloth. Preserve all prior map coordinates."""
from pathlib import Path
import sys,numpy as np,json,cv2,scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from scipy.sparse.linalg import spsolve
from scipy.ndimage import map_coordinates
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.16/Bridge'))
from over16 import pairs
img=cv2.imread(str(T/'clothcuff-source.png'),cv2.IMREAD_COLOR)[::-1,:,::-1].astype('f')/255
def image_at(uv):
 x=uv.T[::-1]*img.shape[0]-.5
 rgb=np.column_stack([map_coordinates(img[...,i],x,order=1,mode='nearest')for i in range(3)])
 return np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
def occupancy(tris,size):
 g=np.zeros((size,size),'u1')
 for p in (tris*size).astype('i'):cv2.fillConvexPoly(g,p,1)
 return g
def place(g,q,scale,margin):
 # Scale down each strip only if required. Texture sampling is independent.
 n=len(g);wh=q.max(0)
 for i in range(56):
  w,h=np.ceil(wh*scale).astype(int)+margin*2+1
  if w+2<n and h+2<n:
   box=cv2.boxFilter(g,cv2.CV_32F,(int(w),int(h)),normalize=False,anchor=(0,0))
   ids=np.flatnonzero(box[1:n-h,1:n-w]==0)
   if len(ids):
    y,x=np.unravel_index(ids[0],(n-h-1,n-w-1));x+=1;y+=1
    g[y:y+h,x:x+w]=1
    return (q*scale+[x+margin,y+margin])/n
  scale*=.89
 raise RuntimeError('atlas has no free area')
def charts(uv,f):
 q,ii=np.unique(uv,axis=0,return_inverse=True);idx=ii.ravel()[f]
 g=sp.coo_matrix((np.ones(idx.size),(idx.ravel(),np.roll(idx,-1,1).ravel())),shape=(len(q),len(q)))
 n,labels=connected_components(g,directed=False)
 return sorted([np.flatnonzero(labels[ii.ravel()]==i)for i in range(n)],key=lambda at:-np.ptp(uv[at],axis=0).prod())
def uvarea(uv,f):
 t=uv[f]
 return .5*np.linalg.det(t[:,1:]-t[:,0:1])

d=np.load(T/'cloth_H0943.npz')
old=np.load(T/'clothHoodSrc_0943.npz')
X=np.load(T/(sys.argv[1]+'.npz')) if len(sys.argv)>1 else None
n=len(old['li']);li=d['li'][n:];p=X['0943'][171].astype('d') if X is not None else d['p'];f0=d['idx'];f=f0[f0.min(1)>=n]-n
assert len(f)>0
print('new corner count',len(li),'triangles',len(f))
tri=li[f]
coords={int(tri[0,0]):np.zeros(2),int(tri[0,1]):np.array([np.linalg.norm(p[tri[0,0]]-p[tri[0,1]]),0])}
for ids in tri:
 a,b,j=ids
 for t in range(3):
  if a in coords and b in coords:break
  a,b,j=b,j,a
 assert a in coords and b in coords and j not in coords,(ids,tri,coords)
 e=coords[b]-coords[a];d3=p[b]-p[a];r=p[j]-p[a]
 coords[j]=coords[a]+(e*(d3@r)+np.array([-e[1],e[0]])*np.linalg.norm(np.cross(d3,r)))/(d3@d3)
uvMM=np.array([coords[j]for j in li])
z=np.linalg.lstsq(uvMM-uvMM.mean(0),p[li,0]-p[li,0].mean(),rcond=None)[0];z/=np.linalg.norm(z)
uvMM=uvMM@np.array([[z[0],-z[1]],[z[1],z[0]]]);uvMM-=uvMM.min(0)
scale=min(965/(uvMM[:,0].max()+.1),420/(uvMM[:,1].max()+.1))
uvNew=(uvMM*scale+30)/1024
u=np.vstack([d['uv'][:n]*.45+[.03,.49],uvNew]).astype('f').astype('d')
print('developed',uvMM.min(0),uvMM.max(0),uvarea(u,f0).min(),pairs(u[f0]))
assert uvarea(u,f0).min()>5e-12 and not pairs(u[f0]).size
c=dict(uv=u,charts=len(charts(u,f0)),extra_charts=1,ppm=scale,res=1024,axis=np.array([0.,0.,1.]))
np.savez(T/'clothUV_H0943.npz',**c)
base=c['uv'][n:]*float(c['res'])/float(c['ppm'])
chart=charts(base,f)
bake=occupancy(np.load(T/'clothHoodBake0.npy'),2048)
art=occupancy(old['衔接带'][old['f']],1024)
extra=np.zeros_like(base);b16=np.zeros_like(base)
for at in chart:
 q=base[at]-base[at].min(0)
 b16[at]=place(bake,q,.45,4)
 extra[at]=place(art,q,2.,5)
for label,q in [('bake',b16),('original band',extra)]:
 a=q.astype('f').astype('d')
 assert a.min()>0 and a.max()<1 and uvarea(a,f).min()>5e-12
 assert not pairs(a[f]).size,label
rgb=np.zeros((len(li),3));ds=np.full(len(li),1.e9);source=np.zeros(len(li),int);idx=np.zeros(len(li),int)
def inward_color(g,iv):
 ids,corner=np.where(g['li'][g['idx']]==iv)
 f=g['idx'][ids];v=g['uv0'][f];anchor=g['uv0'][f[np.arange(len(ids)),corner]]
 for distance in (0,.08,.15,.25,.40,.60,.85,1):
  qq=image_at((1-distance)*anchor+distance*v.mean(1))
  rgb=255*np.where(qq<.0031308,qq*12.92,1.055*qq**(1/2.4)-.055)
  good=(rgb[:,0]<58)&(rgb[:,1]>rgb[:,0])&(rgb[:,2]>1.6*rgb[:,1])
  if np.any(good):return np.median(qq[good],axis=0)
 raise ValueError(('no clean blue border',iv))
for k in ['0937','0940']:
 g=np.load(T/f'cloth_H{k}.npz');sourceverts=X[k][171].astype('d') if X is not None else g['p']
 dist,indices=cKDTree(sourceverts).query(p[li])
 for i in np.flatnonzero(dist<ds):
  uv=np.unique(g['uv0'][g['li']==indices[i]],axis=0)
  rgb[i]=inward_color(g,indices[i])
  source[i]=int(k);ds[i]=dist[i];idx[i]=indices[i]
print('source',np.c_[li,source,idx,ds].round(4))
color=np.c_[rgb,np.ones(len(li))].astype('f')
np.savez(T/'clothHoodDye.npz',color=color,source=source,reference=idx,dist=ds,li=li,bake=b16.astype('f'),art=extra.astype('f'),faces=f,basecount=n)
