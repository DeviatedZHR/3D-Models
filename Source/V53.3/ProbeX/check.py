from pathlib import Path
exec((Path(__file__).parent/'fit.py').read_text('utf8').split('A,pA=test')[0])
t=np.load(R/'X2.npy')
_,ind,iv=np.unique(np.round(q,2),axis=0,return_index=True,return_inverse=True)
iv=iv.ravel();fg=iv[G]
res={}
for name,p0 in [('X1',q),('X2',t)]:
 c,P=test(p0,G);w=P['self']
 h=w[(fg[w[:,0],:,None]!=fg[w[:,1],None,:]).all((1,2))]
 loc=p0[G[h[:,0]]].mean(1)
 print(name,len(w),len(h),'hand',sum(abs(loc[:,0])>370),'trunk',sum(abs(loc[:,0])<=370))
 print('xyz',np.unique(loc.round(-1),axis=0).astype(int)[:12].tolist())
 res[name]=dict(all=int(len(w)),apart=int(len(h)),finger=int(sum(abs(loc[:,0])>370)))
A=q[G];B=t[G];a1=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);a2=np.cross(B[:,1]-B[:,0],B[:,2]-B[:,0]);r=norm(a2)/norm(a1)
print('area',np.percentile(r,[1,5,50,95,99]),'flip',sum((a1*a2).sum(1)<0))
print('flip zone',B[(a1*a2).sum(1)<0].mean(1).round()[:6])
res['normal_change_gt90']=int(sum((a1*a2).sum(1)<0))
(R/'extra.json').write_text(json.dumps(res,indent=1))
