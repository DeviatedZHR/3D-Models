"""Ruled sampling of the closed shells. The input is in millimetres, Z-up."""
from proxy import *
def band(k):
 p,t=load(k);v=p[-1]; t=frame(t); g=t[(v[t,2].min(1)<1030)&(v[t,2].max(1)>730)]
 cx=np.array([0.,-26.,0.])
 rows=11; ids=[]; pts=[]; prm=[]; tri=[]
 for st,ed,n,closed in ([(0,360,72,True)]if k=='in' else [(-138,-14,27,False),(8,127,26,False)]):
  ofs=len(pts)
  for ix,th in enumerate(np.deg2rad(np.linspace(st,ed,n,endpoint=not closed))):
   if ix+1<n or closed:
    for j in range(rows-1):
     a=ofs+rows*ix+j; b=ofs+rows*((ix+1)%n)+j
     tri.extend([[a,a+1,b],[b,a+1,b+1]])
   r=np.array([np.sin(th),np.cos(th),0]);normal=np.cross(r,[0,0,1])
   h=(v-cx)@normal; rad=(v-cx)@r
   ff=g[(h[g].min(1)<=0)&(h[g].max(1)>0)&(rad[g].mean(1)>0)]
   e,_=edges(ff);e=e[(h[e].min(1)<=0)&(h[e].max(1)>0)]
   a,b=e.T;w=h[a]/(h[a]-h[b]); heights=v[a,2]+(v[b,2]-v[a,2])*w
   low=heights.min()+4
   for z in np.linspace(low,997,rows):
    vs=v[ff]-cx; cc=np.stack([vs@normal,vs[:,:,2]-z,np.ones_like(vs[:,:,2])],axis=1)
    ok=abs(np.linalg.det(cc))>1.e-8; ws=np.linalg.inv(cc[ok])[:,:,2]; ins=(ws.min(1)>=-1e-5); ws=ws[ins]; pieces=ff[ok][ins]
    if not len(ws):raise RuntimeError((k,th,z,low))
    result=(p[:,pieces]*ws[None,:,:,None]).sum(2).mean(1)
    pts.append(result);prm.append((ix,z))
 x=np.stack(pts,axis=1).astype('f');f=np.array(tri,dtype='i')
 pin=(np.arange(len(pts))%rows>=rows-2)
 sel=v[:,2]<1000; orig=np.unique(t[sel[t].all(1)])
 d,ind=cKDTree(x[-1]).query(v[orig],k=5);a=1/(d*d+4);a/=a.sum(1,keepdims=True)
 blend=np.clip((975.-v[orig,2])/36.,0,1);blend=blend**2*(3-2*blend)
 print(k,x.shape,f.shape,'distance p50,95,100',np.percentile(d[:,0],[50,95,100]),'height',x[-1,:,2].min(),'pins',pin.sum())
 np.savez(T/('pr_'+k+'.npz'),p=x,f=f,pin=pin,orig=orig,weights=a,neigh=ind,blend=blend)
if __name__=='__main__':
 for k in ['in','out']:band(k)
 for k,ks in [('leg',['body']),('cover',['short']),('col',['body','short'])]:
  o=obstacle(ks);np.savez(T/('pr_'+k+'.npz'),**o)
