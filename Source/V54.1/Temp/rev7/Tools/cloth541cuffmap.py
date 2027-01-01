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
def extend(k,bake):
 sleeve='0938'if k=='0941'else '0939'
 old=np.load(T/f'cloth_{k}.npz');d=np.load(T/f'cloth_C{k}.npz')
 c=np.load(T/f'clothUV_{k}.npz');flow=np.load(T/f'clothFlow_{k}.npz')
 n=len(old['li']);nv=len(old['p']);p=d['p'];li=d['li'];f=d['idx'];idx=li[f]
 print(k,len(p),len(li),len(f),flush=True)
 t=np.load(T/f'clothUV_C{k}.npz')
 base=t['uv']*float(t['res'])/float(t['ppm'])
 chart=charts(base,f)
 assert len(chart)==int(t['charts'])
 # Use the original sleeve and cuff texels as Dirichlet constraints.
 unique,ri=np.unique(li,return_inverse=True);ri=ri.ravel()
 edge=np.unique(np.sort(np.stack([ri[f],np.roll(ri[f],1,1)],2).reshape(-1,2),axis=1),axis=0)
 a,b=edge.T;ds=np.linalg.norm(p[unique[a]]-p[unique[b]],axis=1)
 val=1/np.maximum(ds,.25)
 L=sp.coo_matrix((np.r_[val,val,-val,-val],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(len(unique),len(unique))).tocsc()
 col=np.zeros((len(unique),3));gr=np.zeros((len(unique),2));bound=np.zeros(len(unique),bool)
 seam_rgb={}
 for ref in (k,sleeve):
  orig=np.load(T/f'cloth_{ref}.npz')
  c0=np.load(T/f'clothUV_{ref}.npz')
  ff=np.load(T/f'clothFlow_{ref}.npz')['attribute'][:,:2]*float(c0['res'])/float(c0['ppm'])
  v=(p[:nv] if ref==k else d['arm_pos'])[orig['li']]
  dist,ii=cKDTree(v).query(p[unique])
  ids=(unique<nv)if ref==k else ((unique>=nv)&(dist<.01))
  assert ids.sum()>0,(k,ref,dist.min())
  print('seam',ref,ids.sum(),float(dist[ids].max()))
  bound[ids]=True
  # A split PMX corner may have several colors. Average the actual
  # neighboring texels in linear light, using all corner representatives.
  corr=np.load(R/'Tools/cuff541.npz')[k+'J']
  residual=[]
  for point in np.flatnonzero(ids):
   ov=unique[point] if ref==k else corr[unique[point]-(len(p)-len(corr))]
   assert np.linalg.norm(v[orig['li']==ov]-p[unique[point]],axis=1).max()<.01
   dyes=image_at(np.unique(orig['uv0'][orig['li']==ov],axis=0))
   col[point]=dyes.mean(0)
   linear=np.vstack([dyes,col[point]])
   srgb=255*np.where(linear<.0031308,linear*12.92,1.055*linear**(1/2.4)-.055)
   residual.append(float(np.sqrt(np.mean((srgb[:-1]-srgb[-1])**2,axis=1)).max()))
  seam_rgb[ref]=dict(samples=int(ids.sum()),corner_rgb8_rmse_quantiles_50_95_100=np.percentile(residual,[50,95,100]).round(4).tolist())
  gr[ids]=ff[ii[ids]]
 ix=np.flatnonzero(~bound);fixed=np.flatnonzero(bound)
 if len(ix):col[ix]=spsolve(L[ix,:][:,ix].tocsc(),-L[ix,:][:,fixed]@col[fixed])
 assert np.isfinite(col).all()
 color=np.c_[col[ri],np.ones(len(li))].astype('f')
 uv=np.zeros_like(base);patch=uv.copy();b16=uv.copy();phase=uv.copy()
 occ=occupancy(c['uv'][old['idx']],1024);art=occupancy(old['uv0'][old['idx']],1024)
 import cloth541cuffgrain
 warp,angle,info=cloth541cuffgrain.build(d,base,chart)
 # Repeat coordinates use real millimetres, independent of packed chart density.
 for at in chart:
  src=base[at];q=src-src.min(0)
  uv[at]=place(occ,q,float(c['ppm']),5)
  b16[at]=place(bake,q,.47,4)
  patch[at]=place(art,q,1.25,4)
  anchors=at[bound[ri[at]]]
  v=warp[at].copy()
  if len(anchors):
   x=gr[ri[anchors]]-warp[anchors]
   period=.81*64.
   trans=np.angle(np.mean(np.exp(2j*np.pi*x/period),axis=0))*period/(2*np.pi)
   v+=trans
  phase[at]=v
 phase*=float(c['ppm'])/float(c['res'])

 attr=np.c_[phase,np.zeros(len(li))].astype('f')
 a=np.vstack([c['uv'],uv.astype('f').astype('d')])
 flow_total=np.vstack([flow['attribute'],attr]);ang_total=np.r_[flow['angle'],angle]
 allidx=np.vstack([old['idx'],f+n])
 m=uvarea(a,allidx);assert m.min()>5e-12
 assert not pairs(a[allidx]).size
 for key,u in [('pmx',patch),('bake',b16),('grain',attr[:,:2])]:
  assert uvarea(u.astype('f').astype('d'),f).min()>5e-12,key
  if key!='grain':
   assert u.min()>0 and u.max()<1
   assert not pairs(u[f]).size
 extra=len(chart);ct=len(charts(a,allidx))
 assert ct==int(c['charts'])+extra
 vals={**dict(c),'uv':a,'charts':ct}
 np.savez(T/f'clothUV_CF{k}.npz',**vals)
 np.savez(T/f'clothFlow_CF{k}.npz',attribute=flow_total,angle=ang_total)
 np.savez(T/f'clothCuff_{k}.npz',PMX_UV=patch.astype('f'),KS_Textile541=uv.astype('f'),KS_Bake16=b16.astype('f'),mask=np.ones(len(li),'f'),color=color,attribute=attr,angle=angle,oldcorner=n,charts=ct,extra=extra,idx=f,li=li)
 return dict(warp=info,base_dye_by_source=seam_rgb,prior_loops=n,added_loops=len(li),added_faces=len(f),prior_charts=int(c['charts']),extra_charts=extra,total_charts=ct,shared_cuff_vertices=int(sum(unique<nv)),seam_samples=int(sum(bound)),min_signed_area=m.min(),atlas_overlap=0)
bake=occupancy(np.load(T/'clothcuff-baseatlas.npy'),2048)
out={k:extend(k,bake)for k in ('0941','0942')}
(R/'Audit/cloth541cuff.json').write_text(json.dumps(out,indent=2),'utf8')
