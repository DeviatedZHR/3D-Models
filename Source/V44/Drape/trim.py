"""Maintain the original 951 serrated rim at its sewn side edge instead of leaving it suspended."""
from base import *
from solve import smooth,blur,coords,outloc
from scipy.spatial import cKDTree
def mount(data):
 n=951
 s=P[n];sel=(s[:,0]>.19)&(s[:,2]<.846)&(s[:,1]>-.113)
 rim=s[sel]; assert len(rim)==124
 # Attach to hem of the dark side insert by rest arclength. A continuous backing rail joins the three small metal plates.
 def basis(x,yy,sigma):
  w=np.exp(-.5*((x[None,:]-yy[:,None])/sigma)**2)
  return w/w.sum(1,keepdims=True)
 yy=rim[:,1]
 previous=coords(n)[:,sel]+data['Game_0951'][:,sel]@R
 sleeve=coords(944)+data['Game_0944']@R
 s0=P[944]
 i=(s0[:,0]>.178)&(s0[:,2]<.856)
 w=basis(s0[i,1],yy , .010)*np.exp(-(s0[None,i,2]-.80)/.009)
 w/=w.sum(1,keepdims=True)
 seam=w@sleeve[:,i]
 # Bring the alternating teeth only as far as their open backing rail. Preserve hanging ornament length.
 u=basis(yy,yy,.018)*np.exp((rim[None,:,2]-.81)/.005);u/=u.sum(1,keepdims=True)
 root=u@previous
 offset=seam-root
 offset[:,:,2]+=.012
 offset[:,:,0]-=.001
 offset[:,:,1]*=.69
 line=np.column_stack([np.ones(len(yy)),yy,yy**2])
 fix=blur((line@np.linalg.pinv(line))@offset,.66)
 plane=previous+fix
 data['Game_0951'][:,sel]=outloc(plane-coords(n)[:,sel])
 print('rail F1065 offset bounds mm',mm(fix[F[1065]].min(0)),mm(fix[F[1065]].max(0)))
if __name__=='__main__':
 data=dict(np.load(S/'s5.npz'));mount(data)
 np.savez(S/'round5.npz',**data)
