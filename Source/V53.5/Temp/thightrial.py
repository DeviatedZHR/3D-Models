"""V53.5 | Remove the two upper-leg strap impressions, retaining source indices.
Run with Python + NumPy. Inputs and coordinates are in mm.
"""
from pathlib import Path
import json, numpy as np
D=Path(__file__).resolve().parents[1]
ROOT=D.parent/'V53.4'/'Temp'/'result.npz'
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def transverse(p,f,idx,gain,radial):
    """Reduce the cross-strap dihedral steps at uneven sampling intervals.
    Tangent-plane least squares changes only radii, never Z, topology or pose.
    """
    from scipy.sparse import coo_matrix, eye
    from scipy.sparse.linalg import spsolve
    V=np.zeros_like(p);V[idx,:2]=radial*gain[:,None]
    e=np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()]
    _,inv,count=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True)
    order=np.argsort(inv.ravel())
    start=np.cumsum(count)-count
    i=order[start[count==2]];j=order[start[count==2]+1]
    r=e[i]
    diff=p[r[:,1]]-p[r[:,0]]
    edge=diff/np.linalg.norm(diff,axis=1)[:,None]
    keep=(np.abs(edge[:,2])<.45)&(np.abs(V[r]).sum((1,2))>.01)
    i,j,edge=i[keep]//3,j[keep]//3,edge[keep]
    a,b,c=p[f].transpose(1,0,2)
    N=np.cross(b-a,c-a)
    A=np.linalg.norm(N,axis=1)
    n=N/A[:,None]
    y=np.cross(edge,n[i]+n[j])
    y/=np.linalg.norm(y,axis=1)[:,None]
    rhs=np.einsum('ij,ij->i',n[j]-n[i],y)
    grad=np.cross(n[:,None,:],np.stack([c-b,a-c,b-a],axis=1))/A[:,None,None]
    def row(k):
        return -np.einsum('ijk,ik->ij',grad[k],y)*np.einsum('ijk,ik->ij',V[f[k]],n[k])
    J=coo_matrix((np.c_[row(i),-row(j)].ravel(),(np.repeat(np.arange(len(i)),6),f[np.column_stack([i,j])].ravel())),shape=(len(i),len(p))).tocsr()[:,idx]
    dr=spsolve(J.T@J+eye(len(idx))*.019,J.T@rhs)
    p[idx]+=V[idx]*dr[:,None]
    return p

def thigh(p,f):
    x,y,z=p.T
    use=(z>625)&(z<872)&(np.abs(x)<192)
    idx=np.flatnonzero(use)
    q=p[idx]
    dx=np.abs(q[:,0])-91.
    dy=q[:,1]+3
    h=q[:,2]
    a=np.arctan2(dx,-dy)
    r=np.hypot(dx,dy)
    # Both compression zones follow oblique rings. Measure their elevation in
    # local thigh coordinates and reduce the confidence of compressed samples.
    hz=h-11.7*np.sin(a)-3.1*np.cos(a)
    w=(1-.95*np.exp(-((hz-727)/18.)**4))*(1-.91*np.exp(-((hz-794)/15.)**4))
    # Periodic angular footprint and a continuous height curve preserve the
    # medial adductor contour and the anterior and posterior asymmetries.
    t=(h-751)/110
    u=np.arange(1,8)
    ang=np.column_stack([np.ones(len(a)),np.cos(a[:,None]*u),np.sin(a[:,None]*u)])
    Z=np.polynomial.chebyshev.chebvander(t,4)
    M=np.einsum('ij,ik->ijk',Z,ang).reshape(len(a),-1)
    reg=np.tile(np.r_[0,u,u]**4*.00036,5)+np.repeat(np.arange(5)**4*.0008,15)
    weight=w.copy()
    for _ in range(4):
        fit=np.linalg.solve(M.T@(M*weight[:,None])+np.diag(reg),M.T@(weight*r))
        target=M@fit
        weight=w*np.where(r<target,.45,1.)
    gain=smooth((h-675.)/23)*smooth((854.-h)/25)
    target+=.92*np.exp(-((h-704.)/27.)**2)*np.maximum(-np.sin(a-.08),0.)**5
    target+=.78*np.exp(-((h-706.)/26.)**2)*np.maximum(np.cos(a+2.26),0.)**10
    rho=r+(target-r)*gain
    out=p.copy()
    out[idx,0]=np.sign(q[:,0])*(91.+dx*rho/r)
    out[idx,1]=-3.+dy*rho/r
    out[idx[gain==0]]=p[idx[gain==0]]
    return transverse(out,f,idx,gain,np.c_[np.sign(q[:,0])*dx/r,dy/r])
if __name__=='__main__':
    with np.load(ROOT) as d:p,f=d['p'],d['f']
    q=thigh(p,f)
    np.save(D/'Temp'/'thightrial.npy',q)
    dv=np.linalg.norm(q-p,axis=1)
    print('moved vertices',sum(dv>0),'maximum mm',dv.max(),'mean mm',dv[dv>0].mean())

