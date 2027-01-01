"""E2-R. Same E2 controls, map and readback. Stable contact priority test."""
import experiment as lab
from constraints import *
from surface import query
from pathlib import Path

def guard(M,goal,dest,body,coat,lateral,prev=None):
    # Contact veto after material projection. The moving strip itself remains frozen.
    # Regularize increments as vector fields. Only the sleeve receives feedback.
    ids=M.active
    y=goal.copy()
    if prev is not None:y+=.45*prev*M.mob[:,None]
    y[M.pin]=dest
    ref=y.copy()
    l=np.zeros(len(M.e));b=np.zeros(len(M.h));g=np.zeros_like(y)
    # Rest metric with elastic ease and curvature memory, no clip-conditioned branches.
    theta=signed(goal,M.h)
    phi=theta+.4*np.arctan2(np.sin(M.phi-theta),np.cos(M.phi-theta))
    d=np.clip(length(goal,M.e),M.d*.84,M.d*1.16)
    for step in range(5):
        old=y.copy()
        con=np.full((2,len(y),4),1.e4)
        inner=query(y[ids],*body,90.,True)
        outer=query(y[ids],*coat,10.,False)
        inner[:,0]=np.maximum(inner[:,0]-2.,-5.)
        outer[:,0]=np.maximum(outer[:,0]-1.3,-3.)
        outer[(M.g[ids]<6.) | (outer[:,4]<0) | (outer[:,1:4]@lateral<-.12),0]=1e4
        con[0,ids]=inner[:,:4];con[1,ids]=outer[:,:4]
        xpbd(y,M.mob,M.e,d,M.h,phi,l,b,ref,g,con,old,5,.052,.055)
        # Precondition the increments rather than smoothing the entire garment.
        y[ids]=old[ids]+.80*M.factor((y-old)[ids])
    # Emergency minimization of vertex and facet pressure. Include sampled edges and
    # face interiors. Use damped unilateral projections with graph propagation.
    edges=M.e[(M.mob[M.e]>0).any(1)]
    faces=M.t[(M.mob[M.t]>0).any(1)]
    for step in range(3):
        targets=np.vstack((y[ids],y[edges].mean(1),y[faces].mean(1)))
        data=query(targets,*body,64.,True)
        push=np.minimum(7.,np.maximum(0.,1.8-data[:,0]))[:,None]*data[:,1:4]
        dp=np.zeros_like(y);cnt=np.zeros(len(y))
        dp[ids]=push[:len(ids)]*4.;cnt[ids]=4.
        pos=len(ids)
        for idx in [edges,faces]:
            shifts=push[pos:pos+len(idx)];sel=norm(shifts)>0
            for i in idx[sel].T:
                np.add.at(dp,i,shifts[sel])
                np.add.at(cnt,i,1)
            pos+=len(idx)
        z=dp[ids]/cnt[ids,None]
        y[ids]+=(.42*z+1.25*M.factor(z))*M.mob[ids,None]*ease(M.g[ids,None],0,11)
    return y
if __name__=='__main__':
    lab.e2=guard
    lab.run(lab.P/'relief')
    p=lab.P/'relief'/'run.json'
    r=lab.json.loads(p.read_bytes())
    r['tools']['guard.py']=lab.sha(Path(__file__))
    r['variant']='E2-R'
    lab.write(p,r)

