from probe import *
from engine import legacy_input
root5=Path(__file__).resolve().parents[1]
def readtrack(clip):return np.fromfile(root5/'Motion/Clips'/f'{clip}.bin','<f4').reshape(-1,156,7)
def legacy(anim,folder):
 blocks,contacts=legacy_input.read(anim)
 part=np.full(len(xyz),-1)
 for k in K:part[sel(k)]=k
 overlay,_=legacy_input.decode(folder/'legacy-overlay.gz',np.repeat([int(k[5:]) for k in sorted(meta['objs'],key=lambda i:meta['objs'][i][0])],[v[1] for v in sorted(meta['objs'].values())]),673)
 r,b=matrices(anim)
 xx={}
 for k in K:
  ar=np.arange(sel(k).start,sel(k).stop)
  dx=np.zeros((len(anim),len(ar),3),'f')
  for idx,vec,unit,a in blocks:
   m=part[idx]==k
   if m.any():dx[:,idx[m]-ar[0]]+=vec[None,m]*(a[:,None,None].astype(float)*unit)
  x=skin(r,b,k)
  y=x.copy()
  for u in range(4):
   j=ids[ar,u];y+=w[ar,u][None,:,None]*np.einsum('fnab,fnb->fna',r[:,j],dx)
  chain=[x,y]
  for batch in [contacts,overlay]:
   z=chain[-1].copy()
   for i,items in batch.items():
    for ix,delta in items:
     m=part[ix]==k
     if m.any():z[i,ix[m]-ar[0]]+=delta[m]*.00001
   chain.append(z)
  xx[k]=chain
 return xx
if __name__=='__main__':
 xx=legacy(readtrack('legacy'),root5/'Cache/Web')
 for k in K:
  if k==943:continue
  p,ii=np.unique(xyz[sel(k)],axis=0,return_index=True)
  d,m=cKDTree(xyz[sel(943)]).query(p)
  a=ii[d<1.e-7];b=m[d<1.e-7];print(k,len(a))
  for x,y in zip(xx[k],xx[943]):
   t=np.linalg.norm(x[:,a]-y[:,b],axis=2)*1000
   print('749', np.median(t[48]),t[48].max(),'wave',t[18:84].max(),'all',t.max())
  for key1,arr,r in [(k,xx[k],a),(943,xx[943],b)]:
   print(key1,[np.linalg.norm(v[:,r]-u[:,r],axis=-1).max()*1000 for u,v in zip(arr,arr[1:])])

