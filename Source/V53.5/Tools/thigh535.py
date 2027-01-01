"""V53.5 | Remove the two upper-leg strap impressions, retaining source indices.
Run with Python + NumPy + SciPy. Inputs and coordinates are in mm.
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
    dr=spsolve(J.T@J+eye(len(idx))*.043,J.T@rhs)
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
def sections(P,F,H=np.arange(652.,868.,2),angles=np.arange(-180.,180.,5)):
    u=np.sin(np.radians(angles)); v=-np.cos(np.radians(angles))
    out=[]
    for sign in [1,-1]:
        mask=(P[:,0]*sign>0)&(P[:,0]*sign<201)
        ids=F[mask[F].all(1)]
        A=P[ids]*[sign,1,1]-[91,-3,0]
        low=A[:,:,2].min(1);high=A[:,:,2].max(1)
        radii=[];areas=[];supports=[]
        for z in H:
            a=A[(low<=z)&(high>z)]
            b=np.roll(a,-1,axis=1)
            c=(a[:,:,2]>z)!=(b[:,:,2]>z)
            a=a[c];b=b[c]
            pts=a[:,:2]+(b-a)[:,:2]*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
            a,b=pts[::2],pts[1::2]
            cross=lambda x,y:x[:,0]*y[:,1]-x[:,1]*y[:,0]
            areas.append(np.abs(cross(a,b)).sum()/2)
            supports.append((pts[:,0,None]*u+pts[:,1,None]*v).max(0))
            # Intersect a horizontal ray with the slice's segments.
            d=b-a
            den=u*d[:,1,None]-v*d[:,0,None]
            den[np.abs(den)<1e-12]=1.e-12
            t=(a[:,0,None]*v-a[:,1,None]*u)/den
            r=cross(a,b)[:,None]/den
            r[(t<-1e-7)|(t>1+1e-7)]=-1
            radii.append(r.max(0))
        out.append((np.asarray(radii),np.asarray(areas),np.asarray(supports)))
    return tuple(np.array(v)for v in zip(*out))

def audit(p,q,f):
    import hashlib
    H=np.arange(652.,868.,2.)
    ang=np.arange(-180.,180.,5)
    Z=H[:,None]-11.7*np.sin(np.radians(ang))-3.1*np.cos(np.radians(ang))
    m1=np.abs(Z-727)<14
    m2=np.abs(Z-794)<14
    band=m1|m2
    dv=np.linalg.norm(q-p,axis=1)
    mask=(p[:,2]>675)&(p[:,2]<854)&(np.abs(p[:,0])<192)
    assert np.array_equal(p[~mask],q[~mask]) and np.array_equal(p[:,2],q[:,2])
    e=np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()]
    _,inv,count=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True)
    order=np.argsort(inv.ravel())
    start=np.cumsum(count)-count
    i=order[start[count==2]];j=order[start[count==2]+1]
    r=e[i];c=p[r].mean(1)
    edge=p[r[:,1]]-p[r[:,0]]
    valid=(abs(c[:,0])<186)&(c[:,2]>675)&(c[:,2]<854)&(np.abs(edge[:,2])<.5*np.linalg.norm(edge,axis=1))
    i,j=i[valid]//3,j[valid]//3
    def unit(v):
        return v/np.linalg.norm(v,axis=1)[:,None]
    def metrics(v):
        a,b,c=v[f].transpose(1,0,2)
        n=unit(np.cross(b-a,c-a))
        dihed=np.degrees(np.arccos(np.clip(np.sum(n[i]*n[j],axis=1),-1,1)))
        R,A,S=sections(v,f,H,ang)
        assert (R>0).all()
        depth=np.maximum(0,(np.roll(R,13,1)+np.roll(R,-13,1))*.5-R)
        volume=A[:,(H>=676)&(H<=854)]
        volume=(volume[:,1:]+volume[:,:-1]).sum()/1000.
        return n,dict(volume_ml=float(volume),inner_gap_min_mm=float(np.min(182.-S[:,:,18].sum(0))),
                      transverse_dihedral_deg_p50_p95_max=np.percentile(dihed,[50,95,100]).tolist(),
                      chord_depth_mm_p50_p95_max=np.percentile(depth[:,band],[50,95,100]).tolist(),
                      lower_band_max_mm=float(depth[:,m1].max()),upper_band_max_mm=float(depth[:,m2].max()),
                      max_front_lateral_back_medial_mm=np.where(band,depth,0).max((0,1))[[36,54,0,18]].tolist())
    n0,a=metrics(p);n1,b=metrics(q)
    result=dict(method='Horizontal triangle slices every 2 mm. Two legs x 72 directions at 5 deg. Positive radial depth below chord between Z-26 and Z+26, within +/-14 mm of Z=727 and 794 +11.7 sin(a)+3.1 cos(a); a=0 anterior, a=90 lateral. Depth includes natural contour curvature. Volume from both thighs at Z676..854 via trapezoidal integration. Transverse edges use original |dz|/length<0.5, edge midpoint Z675..854, |x|<186.',
                source='V53.4/Temp/result.npz',destination='V53.5/Temp/body.npy',
                array_sha256=hashlib.sha256(q.tobytes()).hexdigest(),
                points=int(len(p)),triangles=int(len(f)),changed_vertices=int(sum(dv>0)),
                unchanged_vertices=int(sum(dv==0)),changed_xy_only=True,all_other_coordinates_equal=True,
                maximum_mm=float(dv.max()),moved_mean_mm=float(dv[dv>0].mean()),
                transverse_edges=int(len(i)),flipped_faces=int(np.sum((n0*n1).sum(1)<=0)),
                before=a,after=b,volume_delta_percent=float(100*(b['volume_ml']/a['volume_ml']-1)))
    dst=D/'Audit'/'thigh.json'
    if dst.exists():
        old=json.loads(dst.read_text(encoding='utf-8'))
        if old.get('array_sha256')==result['array_sha256'] and 'static_bvh' in old:result['static_bvh']=old['static_bvh']
    dst.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    return result

if __name__=='__main__':
    with np.load(ROOT) as d:p,f=d['p'],d['f']
    q=thigh(p,f)
    body=D/'Temp'/'body.npy'
    if not body.exists() or not np.array_equal(np.load(body),q):np.save(body,q)
    audit(p,q,f)
    dv=np.linalg.norm(q-p,axis=1)
    print('moved vertices',sum(dv>0),'maximum mm',dv.max(),'mean mm',dv[dv>0].mean())

