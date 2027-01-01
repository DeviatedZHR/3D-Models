from chestLocus import *
import torch as tr,sys,time
tr.set_num_threads(2);tr.set_num_interop_threads(1)
start=time.time();file=np.load(T/'chestInit.npz');ns=file['ns'];idx=file['idx']
ff=f[np.isin(f,inc).any(1)];fl=np.unique(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]).copy(),axis=0);fl=np.unique(np.sort(fl,1),axis=0)
g=f[np.isin(f,np.unique(ff)).sum(1)>=2];edgeMap={}
for i,row in enumerate(g):
 for a,b in zip(row,np.roll(row,-1)):edgeMap.setdefault(tuple(sorted([a,b])),[]).append(i)
ea,eb,fa,fb=zip(*[(*k,*v)for k,v in edgeMap.items() if len(v)==2 and np.isin(k,inc).any()])
edge=np.stack([ea,eb],1);fa=np.array(fa);fb=np.array(fb)
M=np.unique(np.r_[g.ravel(),inc]);inds=np.zeros(len(p),int);inds[M]=np.arange(len(M))
S=np.unique(np.r_[np.arange(0,170,3),171,37,122,130,150,156,160,61,29])
def x(z):return tr.as_tensor(z,dtype=tr.float64)
def l(z):return tr.linalg.vector_norm(z,dim=-1).clamp(min=1e-8)
def cross(z):return tr.linalg.cross(z[:,:,1]-z[:,:,0],z[:,:,2]-z[:,:,0])
base=x(P[S][:,M]);ind=inds[inc];g=inds[g];ff=inds[ff];fl=inds[fl]
b=x((np.concatenate([P[:,ns],D[:,idx]],2)-P[:,inc,None])[S])
q=x(file['q'][S]);n=x(file['n'][S]);min1=x(np.r_[np.full(len(inc),2.6),np.full(len(ff),1.65)])
v0=base[:,fl[:,1]]-base[:,fl[:,0]];r0=l(v0)
ft=cross(base[:,g]);ar=l(ft);norm0=ft/ar[:,:,None];cmin=tr.minimum(((tr.cat([base[:,ind],base[:,ff].mean(2)],1)-q)*n).sum(-1)*.94,min1)
sk=tr.tensor(np.isin(inc,core))
iscr=np.isin(edge,core);edw=x(np.where(iscr.sum(1)==2,1.75,np.where(iscr.any(1),1.,.2)))
edw[np.isin(edge,[259,272,274,279,317,134,132,138,133]).all(1)]*=3
cr=(tr.minimum(l(base[:,inds[edge[:,1]]]-base[:,inds[edge[:,0]]]),x(20.))/10).clamp(min=.2)
faceweight=(np.isin(M[g],core).sum(1))
target=x(np.array([3.6 if a in core else 6.5 for a in inc]))
target[tr.tensor(np.isin(inc,[166,163,168,259]))]=5
target[tr.tensor(np.isin(inc,[251,248,255,167,169,164]))]=21
# Falloff at sleeve join.
conf=x(np.array([1.0 if a in core else .11 for a in inc]))
bias=tr.minimum(l(base[:,ind]-q[:,:len(ind)]),target)
rmax=(l(base[:,ind]-q[:,:len(ind)])-l(base[-1:,ind]-q[-1:,:len(ind)])).clamp(min=0)
ob=tr.nn.Parameter(tr.zeros((len(inc),b.shape[2]),dtype=tr.float64))
cap=x([13 if a in core else 6 for a in inc])
cap[tr.tensor(np.isin(inc,[248,251,255,167,169,164,273,277,125,131,121,319]))]=5.2
cap[tr.tensor(np.isin(inc,[268,266,280,258,159,142,143,141]))]=2.4
gain=x(~np.isin(inc,[167,169]))[:,None]
gain[inc==168]=.33
def terms():
 delta=gain*(ob[None,:,:,None]*b).sum(2)
 y=base.clone();y[:,ind]=y[:,ind]+delta
 h=cross(y[:,g]);r=l(h);no=h/r[:,:,None];lar=r/ar
 pos=tr.cat([y[:,ind],y[:,ff].mean(2)],1)
 gaps=((pos-q)*n).sum(-1)
 e=y[:,fl[:,1]]-y[:,fl[:,0]];le=l(e)/r0
 ca=(no[:,fa]*no[:,fb]).sum(-1)
 ang=1.-ca
 turn=(h*norm0).sum(-1)/ar
 dist=tr.relu(gaps[:,:len(ind)]-bias-.75*rmax)
 energy=dict(smooth=((ang+ang**2*2.5)*edw*cr).mean()*3120,fit=((dist**2)*conf).mean()*5.3,
  strain=((le-1)**2).mean()*110, displacement=((l(delta)/cap)**2).mean()*6.0,
  orient=(tr.relu(.19-turn)**2).mean()*66000,ret=tr.relu(.51-le).square().mean()*48000,
  lens=tr.relu(le-1.43).square().mean()*22000,tiny=tr.relu(.5-lar).square().mean()*18000,
  stretch=tr.relu(lar-1.9).square().mean()*18000,
  safe=(tr.relu(cmin-gaps)**2).mean()*5900,
  reg=ob.square().sum()*.26+tr.relu(-ob).square().sum()*.76)
 return energy,(le,turn,gaps,delta,ang,lar)
opt=tr.optim.LBFGS([ob],lr=1,max_iter=24,line_search_fn='strong_wolfe',history_size=36)
def step():
 opt.zero_grad();loss=sum(terms()[0].values());loss.backward();return loss
for j in range(13):
 if j:opt.step(step)
 with tr.no_grad():
  en,(le,turn,gap,de,ang,lar)=terms()
  if j%3==0:print(j,{k:round(float(v),2)for k,v in en.items()},'lim',np.round([le.min(),turn.min(),lar.min(),(gap-cmin).min(),gap[-1,:len(inc)][sk].mean(),ang[-1][edw>0.9].mean(),time.time()-start],3),flush=True)
  if j:
   w=(ob*gain).detach().numpy()
   np.savez('Tools/chestE.npz',inc=inc,ns=ns,idx=idx,w=w,mapping=m)
for k,i in enumerate(inc):
 if i in core:print(i,'shift',de[-1,k].numpy().round(2),'clear',round(float(gap[-1,k]),2))
