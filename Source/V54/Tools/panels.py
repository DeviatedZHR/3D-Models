import numpy as np,sys,json,time
from weave import R,save
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy import ndimage
sys.path.insert(0,str(R.parent/'V53.16/Bridge'))
from over16 import pairs
def panel(k):
 name='Pearl'if k=='Dress'else'Indigo'
 d=np.load(R/'Temp'/f'{k}.npz')
 u=d['uv'];p=d['p'][d['li']];f=d['idx']
 xy,ids=np.unique(u,axis=0,return_inverse=True);ids=ids.ravel()
 idx=ids[f]
 g=coo_matrix((np.ones(idx.size),(idx.ravel(),np.roll(idx,-1,1).ravel())),shape=(len(xy),len(xy)))
 n,labels=connected_components(g,directed=False)
 tags=labels[ids];ftag=tags[f[:,0]]
 a,b,c=np.moveaxis(p[f],1,0)
 area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
 t=u[f];v,w=t[:,1]-t[:,0],t[:,2]-t[:,0]
 size=.5*(v[:,0]*w[:,1]-v[:,1]*w[:,0])
 assert size.min()>0
 scale=np.sqrt(np.bincount(ftag,weights=area)/np.bincount(ftag,weights=size))
 # Local chart units in measured square millimetres. Align dominant vertical axis toward the top.
 blocks=[]
 for i in range(n):
  at=np.flatnonzero(tags==i)
  r=u[at]-u[at].mean(0)
  z=np.linalg.lstsq(r,p[at,2]-p[at,2].mean(),rcond=None)[0]
  norm=np.linalg.norm(z)
  if norm>0:
   z/=norm;r=r@np.array([[z[1],z[0]],[-z[0],z[1]]])
  r-=r.min(0);r*=scale[i]
  if r.max()<.001:r=(u[at]-u[at].min(0))*1000
  blocks.append([at,r,np.maximum(r.max(0),.0001)])
 res=2048;pad=5
 def fit(density):
  H=np.zeros(res,'i');out=np.zeros_like(u)
  for at,r,box in sorted(blocks,key=lambda a:-a[-1][1]):
   sc=max(density,3/max(box))
   w,h=np.ceil(box*sc).astype(int)+pad*2
   if w>res or h>res:return None
   y=ndimage.maximum_filter1d(H,size=w,mode='nearest')[w//2:w//2+res-w+1]
   x=int(y.argmin());b=H[x:x+w].max()
   if b+h>res:return None
   out[at]=r*sc+np.array([x,b])+pad
   H[x:x+w]=b+h
  return out/res
 lo=0;hi=8
 for _ in range(14):
  t=(lo+hi)/2
  if fit(t)is None:hi=t
  else:lo=t
 v=fit(lo).astype('f').astype('d')
 tris=v[f];du,dv=tris[:,1]-tris[:,0],tris[:,2]-tris[:,0];areas=(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])*.5
 print(name,'charts',n,'px/mm',lo,'occ',areas.sum(),'min',areas.min(),'bad',sum(areas<5e-12),flush=True)
 assert areas.min()>=5e-12 and v.min()>0 and v.max()<1
 ov=pairs(tris);print('pairs',ov.shape,flush=True)
 assert not ov.size
 np.save(R/'Temp'/(k+'_atlas.npy'),v)
 # Barycentric migration of standing height, independent of future deformation.
 zmap=np.zeros((res,res),'f')
 for xyz,tex in zip(p[f],tris*res-.5):
  ij=np.maximum(0,np.ceil(tex.min(0)).astype(int));end=np.minimum(res-1,np.floor(tex.max(0)).astype(int))
  if np.any(ij>end):continue
  i,j=ij;ex,ey=end
  x=np.arange(i,ex+1)-tex[0,0];y=np.arange(j,ey+1)[:,None]-tex[0,1]
  a,b=tex[1:]-tex[0];det=a[0]*b[1]-a[1]*b[0]
  w1=(x*b[1]-y*b[0])/det;w2=(a[0]*y-a[1]*x)/det
  take=(w1>=0)&(w2>=0)&((w1+w2)<=1)
  values=xyz[0,2]+w1*(xyz[1,2]-xyz[0,2])+w2*(xyz[2,2]-xyz[0,2])
  zmap[j:ey+1,i:ex+1][take]=values[take]
 idx=ndimage.distance_transform_edt(zmap==0,return_indices=True,return_distances=False)
 z=zmap[tuple(idx)]
 def smooth(q):
  q=np.clip(q,0,1);return q*q*(3-2*q)
 top=smooth((z-1100)/90)
 hem=1-smooth((z-(802 if k=='Dress' else 826))/60)
 waist=np.exp(-((z-1085)/67)**2)
 save(name+'_Tailor.png',np.stack([top,hem,waist],2))
 return dict(charts=n,pixel_per_mm=lo,uv_area=areas.sum(),smallest=float(areas.min()),intersections=ov.shape[1],size=res,pad=pad,min_box_spacing=10,triangles=len(f))
if __name__=='__main__':
 (R/'Audit/packing.json').write_text(json.dumps({k:panel(k)for k in ['0940','Dress']},indent=2))

