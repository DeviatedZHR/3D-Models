import sys,numpy as np,json,struct,zlib,shapely as sh
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy import ndimage
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.16/Bridge'))
from over16 import pairs,intersects
def area(t):
 a,b,c=np.moveaxis(t,1,0)
 v,w=b-a,c-a
 return .5*(v[:,0]*w[:,1]-v[:,1]*w[:,0])
def join(k):
 d=np.load(R/'Temp'/f'cloth_{k}.npz')
 u=d['uv'].copy();li=d['li'];p=d['p'][li];f=d['idx'];polys=d['polys']
 if k in ('F0937','G0937','R0937','Q0937','C0941','C0942','H0943'):
  ref=np.load(R/'Temp/cloth_0937.npz')
  delta=np.ones(len(li)) if k in ('C0941','C0942','H0943') else np.linalg.norm(d['p']-ref['p'],axis=1)[li]
  polys=d['polys'];change=np.unique(polys[np.max(delta[f],1)>.015])
  if k in ('G0937','R0937','Q0937','C0941','C0942','H0943'):change=np.unique(d['polys'])
  for j in change:
   corner=np.unique(f[polys==j]);pts=p[corner];a,b,c=pts[:3];n=np.cross(b-a,c-a)
   q=np.zeros((len(corner),2));ll=np.linalg.norm(b-a);q[1,0]=ll;q[2,:]=[(b-a)@(c-a)/ll,np.linalg.norm(n)/ll]
   if len(corner)>3:
    for m in range(3,len(corner)):
     x=pts[m]-pts[0];y=pts[m-1]-pts[0];z=q[m-1]
     q[m]=(z*(x@y)+np.array([-z[1],z[0]])*np.linalg.norm(np.cross(y,x)))/(y@y)
    turn=area(np.stack([q,np.roll(q,-1,0),np.roll(q,-2,0)],1))
    if turn.min()<=1e-5:
     ang=np.arange(len(q))*2*np.pi/len(q)
     ideal=np.stack([np.cos(ang),np.sin(ang)],1) * np.linalg.norm(pts-np.roll(pts,1,0),axis=1).mean()/np.sqrt(2)
     for alpha in np.arange(.025,1.01,.025):
      trial=(1-alpha)*q+alpha*ideal
      if area(np.stack([trial,np.roll(trial,-1,0),np.roll(trial,-2,0)],1)).min()>1e-4:q=trial;break
   u[corner]=q*.001+[3.+j,2]
  assert area(u[f]).min()>0
 # newly appended triangular faces if no texture layer. Canonical development per triangle.
 bad=np.flatnonzero(area(u[f])<1e-15)
 for j in bad:
  ids=f[j]
  tri=p[ids];a,b=tri[1:]-tri[0];h=max(np.linalg.norm(a),1e-6);x=(a@b)/h;y=np.linalg.norm(np.cross(a,b))/h
  u[ids]=np.array([[0,0],[h,0],[x,max(y,1e-4)]])*.001 + [3+j,2]
 xy,ii=np.unique(u,axis=0,return_inverse=True);ii=ii.ravel()
 idx=ii[f]
 g=coo_matrix((np.ones(idx.size),(idx.ravel(),np.roll(idx,-1,1).ravel())),shape=(len(xy),len(xy)))
 n,labels=connected_components(g,directed=False)
 tag=labels[ii];ftag=tag[f[:,0]]
 a,b,c=np.moveaxis(p[f],1,0)
 geomarea=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
 fsize=area(u[f]);assert fsize.min()>0
 sc=np.sqrt(np.bincount(ftag,weights=geomarea)/np.bincount(ftag,weights=fsize))
 uv=(u-xy[0])*sc[tag,None];sizes=area(uv[f])
 blocks={i:np.flatnonzero(ftag==i) for i in range(n)}
 lines={i:np.flatnonzero(tag==i) for i in range(n)}
 weights=dict(enumerate(np.bincount(ftag,weights=geomarea)))
 adj={i:set()for i in blocks}
 e=li[f];j=np.sort(np.stack([e,np.roll(e,1,axis=1)],2),2).reshape(-1,2)
 order=np.argsort(j[:,0]*len(p)+j[:,1]);sel=order[np.flatnonzero((j[order[:-1]]==j[order[1:]]).all(1))]
 for a,b in zip(ftag[sel//3],ftag[order[np.flatnonzero((j[order[:-1]]==j[order[1:]]).all(1))+1]//3]):
  if a!=b:adj[a].add(b);adj[b].add(a)
 def merge(big,small):
  aa=lines[big];bb=lines[small]
  keys,i,j=np.intersect1d(li[aa],li[bb],return_indices=True)
  if len(keys)<2:return False
  x=uv[aa[i]];y=uv[bb[j]]
  M=(y-y.mean(0)).T@(x-x.mean(0))
  U,S,V=np.linalg.svd(M)
  if np.linalg.det(U@V)<0:U[:,-1]*=-1
  rot=U@V
  yp=(y-y.mean(0))@rot
  s=(yp*(x-x.mean(0))).sum()/max((yp*yp).sum(),1.e-8)
  if s<.72 or s>1.32:return False
  if np.linalg.norm(s*yp+x.mean(0)-x,axis=1).max()>max(.3,np.sqrt(weights[small])*.13):return False
  prev=uv[bb].copy()
  ub=(prev-y.mean(0))@rot*s+x.mean(0)
  for v,coord in zip(keys,x):ub[li[bb]==v]=coord
  uv[bb]=ub
  smallF=blocks[small];largeF=blocks[big]
  tr=uv[f[smallF]];r=area(tr)/sizes[smallF]
  if k in ('F0937','G0937','R0937','Q0937','C0941','C0942','H0943'):
   lengths=np.linalg.norm(tr-np.roll(tr,1,1),axis=2)
   tri3=p[f[smallF]];phys=np.linalg.norm(tri3-np.roll(tri3,1,1),axis=2)
   ratio=lengths/(phys+1e-10)
   if ratio.min()<.78 or ratio.max()>1.27:uv[bb]=prev;return False
  if r.min()<.48 or r.max()>1.95:
   uv[bb]=prev;return False
  # all convex loop combinations including changing diagonals
  if k!='Dress':
   allbb=np.isin(f,bb).all(1)
   ix,ix0=np.unique(polys[allbb],return_index=True)
   for poly in ix:
    active=np.unique(f[polys==poly])
    if len(active)<4:continue
    test=area(np.stack([uv[active],uv[np.roll(active,-1)],uv[np.roll(active,-2)]],1))
    if test.min()<=1e-6:uv[bb]=prev;return False
  v=uv[f[largeF]]
  lo,hi=tr.min((0,1)),tr.max((0,1))
  v=v[np.all((v.max(1)>=lo)&(v.min(1)<=hi),1)]
  t=np.concatenate([tr,v])
  boxes=sh.box(*t.min(1).T,*t.max(1).T)
  x1,x2=sh.STRtree(boxes).query(boxes[:len(tr)])
  keep=x1<x2
  # normalize shared segments to reduce numerical noise
  hit=intersects(t/1000,(x1[keep],x2[keep]))
  if hit.any():uv[bb]=prev;return False
  lines[big]=np.r_[aa,bb];blocks[big]=np.r_[largeF,smallF];weights[big]+=weights[small]
  adj[big].update(adj[small]);adj[big].discard(small);adj[big].discard(big)
  for a0 in adj[small]:
   if a0==big:continue
   adj[a0].discard(small);adj[a0].add(big)
  del adj[small],lines[small],blocks[small],weights[small]
  return True
 for it in range(4):
  before=len(lines)
  for i in sorted(list(lines),key=lambda a:weights[a]):
   if i not in lines:continue
   for j in sorted(adj[i],key=lambda a:-weights[a]):
    if weights[j]<weights[i]:continue
    if merge(j,i):break
  print(k,n,before,len(lines),flush=True)
  if before==len(lines):break
 blocks2=[]
 mid=np.sign(np.mean(p[:,0]));axis=np.array([0.,0.,1.])
 if k in ('0938','0939','0941','0942','0935','0936','C0941','C0942'):axis=np.array([-.405*mid,.055,.913])
 if k in ('0948','0949','0950'):
  axis=np.linalg.eigh(np.cov(p.T))[1][:,-1];axis*=np.sign(axis[2])
 for i,at in lines.items():
  r=uv[at]-uv[at].mean(0)
  z=np.linalg.lstsq(r,(p[at]-p[at].mean(0))@axis,rcond=None)[0]
  if np.linalg.norm(z)>.0001:
   z/=np.linalg.norm(z);r=r@np.array([[z[1],z[0]],[-z[0],z[1]]])
  r-=r.min(0)
  if k not in ('G0937','R0937','Q0937','C0941','C0942','H0943'):r*=np.sqrt(weights[i]/area(uv[f[blocks[i]]]).sum())
  blocks2.append([at,r,np.maximum(r.max(0),.0001)])
 res=2048 if k in ('Dress','0940')else 1024;pad=6
 def fit(density):
  H=np.zeros(res,'i');out=np.zeros_like(u)
  for at,r,box in sorted(blocks2,key=lambda a:-a[-1][1]):
   sc=density if k in ('G0937','R0937','Q0937','C0941','C0942','H0943') else max(density,4/max(box))
   w,h=np.ceil(box*sc).astype(int)+pad*2
   if w>res or h>res:return None
   y=ndimage.maximum_filter1d(H,size=w,mode='nearest')[w//2:w//2+res-w+1]
   x=int(y.argmin());b=H[x:x+w].max()
   if b+h>res:return None
   out[at]=r*sc+np.array([x,b])+pad
   H[x:x+w]=b+h
  return out/res
 lo=0;hi=16
 for _ in range(14):
  t=(lo+hi)/2
  if fit(t)is None:hi=t
  else:lo=t
 v=fit(lo).astype('f').astype('d')
 tris=v[f];areas=area(tris)
 print(k,'charts',n,len(lines),'px/mm',lo,'occ',areas.sum(),'min',areas.min(),'bad',sum(areas<5e-12),flush=True)
 assert areas.min()>=5e-12 and v.min()>0 and v.max()<1
 ov=pairs(tris);print('pairs',ov.shape,flush=True)
 assert not ov.size
 out=dict(uv=v,charts=len(lines),old=n,ppm=lo,res=res,axis=axis)
 np.savez(R/'Temp'/('clothUV_'+k+'.npz'),**out)
 stats=dict(charts=len(lines),previous=n,pixel_per_mm=lo,uv_area=areas.sum(),smallest=float(areas.min()),intersections=ov.shape[1],size=res,min_box_spacing=2*pad,triangles=len(f),subpixel=int((areas*res**2<1).sum()),axis=axis.tolist())
 (R/('Temp' if k=='Q0937' else 'Audit')/('clothUV_'+k+'.json')).write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':
 for k in sys.argv[1:]:join(k)
