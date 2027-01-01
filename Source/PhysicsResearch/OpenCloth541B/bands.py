from proxy import *
def ribbon(k,hi):
 p,f=load(k);f=frame(f);v=p[-1]
 e,n=edges(f)
 rows=14;cols=4;x=[];t=[]
 for i,z in enumerate(np.linspace(hi,v[:,2].min()+3,rows)):
  j=e[(v[e,2].min(1)<=z)&(v[e,2].max(1)>z)]
  a,b=j.T
  q=p[:,a]+((z-v[a,2])/(v[b,2]-v[a,2]))[None,:,None]*(p[:,b]-p[:,a])
  u=q[-1,:,0];w=(u-u.min())/max(.001,u.max()-u.min())
  for c,r in enumerate(np.linspace(.08,.92,cols)):
   weights=np.exp(-((r-w)/.17)**2)
   x.append((q*(weights/weights.sum())[None,:,None]).sum(1))
   if i and c:
    a=cols*i+c;t.extend([[a-cols-1,a,a-1],[a-cols-1,a-cols,a]])
 P=np.stack(x,1).astype('f')
 print(k,P.shape,'range',P[-1,:,2].min(),P[-1,:,2].max())
 np.savez(T/('pr_'+k+'.npz'),p=P,f=np.array(t,'i'),pin=np.arange(len(x))<cols*2)
ribbon('0948',1297);ribbon('0950',1275)
parts=[];faces=[];offset=0
for k in ['in','out']:
 p,t=load(k);v=p[-1];f=frame(t)
 ok=(v[:,2]>1005)&(v[:,2]<1330)&(v[:,1]<-45)&(abs(v[:,0])<157)
 f=f[ok[f].all(1)]
 ids,g=np.unique(f,return_inverse=True)
 parts.append(p[:,ids]);faces.append(g.reshape(-1,3)+offset);offset+=len(ids)
np.savez(T/'pr_chest.npz',p=np.concatenate(parts,1),f=np.vstack(faces).astype('i'))