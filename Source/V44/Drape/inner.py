from solve import *
from guard import *
data=dict(np.load(S/'candidate.npz'))
t=I[946];p=P[946]
a,b,c=p[t].transpose(1,0,2)
N=orient(np.cross(b-a,c-a))
sel=(abs(p[:,0])<.121)&(p[:,1]<-.105)&(p[:,2]<.975)
ids=np.unique(t[(N[:,1]>.69)&sel[t].all(1)])
Q=p[ids]
g=coords(946)+data['Game_0946']@R
cen=g[:,ids]
# opposite diagonals of a double-sided quad intersect when its lifted shell forms a saddle
b0=orient(np.cross(g[:,1254]-g[:,1250],g[:,1273]-g[:,1250]))
b1=orient(np.cross(g[:,1250]-g[:,1275],g[:,1273]-g[:,1275]))
v=orient(b0+b1)
a=coords(849)
hip=blur(smooth(-a[:,abs(P[849][:,2]-.555)<.024,1].mean(1),.173,.279),.8)
gap=.5*((g[:,1254]+g[:,1275]-g[:,1250]-g[:,1273])*v).sum(1)
depth=blur((gap+.0028).clip(0,.011)*hip,.52)
mask=smooth(abs(Q[:,0]+.036),.085,.019)*smooth(Q[:,2],.886,.838)*smooth(Q[:,2],.765,.798)
d=-depth[:,None,None]*v[:,None,:]*mask[None,:,None]
body=np.concatenate([coords(n)for n in [849,850]],1)
tris=np.concatenate([I[849],I[850]+len(P[849])]).astype(np.uint32)
d*=protect(cen,d,body,tris,.004*np.ones(len(ids)))[...,None]
data['Game_0946'][:,ids]+=outloc(d)
print('adjustments',mm(depth[F[1056]:F[1066]]),len(ids),mm(length(d).max()))
np.savez(S/'candidate2.npz',**data)
