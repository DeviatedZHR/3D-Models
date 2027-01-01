"""Independent local readback after delta quantization, millimetres."""
from experiment import *
from constraints import length,signed
from surface import query,refit,build_forest,njit,ray_hits
from geometry import crossing
from functools import lru_cache

@njit
def self_intersections(X,T,N,B):
    n=0;lengthsum=0.
    for f in range(len(T)):
        a,b,c=T[f]
        j=0
        while j<len(N):
            skip=False
            for k in range(3):
                if min(X[a,k],X[b,k],X[c,k])>B[j,k+3] or max(X[a,k],X[b,k],X[c,k])<B[j,k]:skip=True;break
            if skip:
                j=N[j,0];continue
            for g in range(max(f+1,N[j,1]),N[j,1]+N[j,2]):
                yes=False
                for v in T[g]:
                    if v==a or v==b or v==c:yes=True
                if yes:continue
                x,t,l,d=crossing(X,T,f,g)
                if l>0:n+=1;lengthsum+=l
            j+=1
    return n,lengthsum

def accel(M):
    idx,n,_=build_forest(M.p,M.t,np.zeros(len(M.t),'i'))
    return np.ascontiguousarray(M.t[idx]),n
def area(t):
    return norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
def sample_depth(y,M,body):
    # Test every node and face centre. Branch on the current peak: by the
    # distance Lipschitz bound discard subtriangles that cannot exceed it.
    d=query(y,*body,128.,True)[:,0]
    pin=d[M.pin];ids=M.active
    tri=y[M.t];which=np.arange(len(tri))
    pick=int(d.argmin());low=float(d[pick]);pos=y[pick];cnt=len(y)
    src='node-'+str(M.ix[pick])
    refine=0
    while len(tri):
        ctr=tri.mean(axis=1)
        sd=query(ctr,*body,128.,True)[:,0];cnt+=len(ctr)
        j=sd.argmin()
        if sd[j]<low:low=float(sd[j]);pos=ctr[j];src='face-'+str(which[j])
        r=norm(tri-ctr[:,None]).max(1)
        keep=(sd-r<min(0.,low))&(r>.48)
        if not np.any(keep):break
        a,b,c=tri[keep].transpose(1,0,2)
        l,m,n=(a+b)*.5,(b+c)*.5,(c+a)*.5
        tri=np.concatenate([np.stack(h,axis=1)for h in ((a,l,n),(l,b,m),(n,m,c),(l,m,n))])
        which=np.tile(which[keep],4)
        refine+=1
        if refine>11:raise ArithmeticError('Subdivisions did not converge')
    votes=sum(int(ray_hits(*body,0,tuple(pos),r,False))%2 for r in ((.37,-.83,.17),(.96,.34,-.16),(-.77,.52,.37),(-.49,-.41,-.89),(.36,.79,.85)))
    return dict(body_d_mm=max(0.,-low),node_d_mm=max(0.,-float(d.min())),pin_d_mm=max(0.,-float(pin.min())),free_d_mm=max(0.,-float(d[ids].min())),node_inside=int((d<0).sum()),pinned_inside=int((pin<0).sum()),worst=src,peak_xyz_mm=' '.join(f'{a:.4f}' for a in pos),peak_inside_votes_of5=votes,samples=cnt)
def trial(out):
    t0=time.perf_counter();meshes={k:Mesh(k) for k in parts}
    tbl={k:accel(m)for k,m in meshes.items()}
    rows=[];bg=[];half=[]
    for clip,(lo,hi) in spans.items():
        ts=np.arange(lo,hi+1);p=np.load(out/f'{clip}.npz')
        assert np.array_equal(p['frames'],ts)
        X,Y,R,B=load(clip,ts)
        A={k:reader.gl.skin(R,B,k)*1e3 for k in parts}
        dx={k:p[k].astype(float)*.01 for k in p if k!='frames'}
        hist={}
        for i,f in enumerate(ts):
            x={k:v[i]*1000 for k,v in X.items()}
            body=scene((0,),x)
            # Sentinel: self-intersection of the body can make a signed solid ambiguous.
            if i==0 or i==len(ts)-1 or i%8==0 or (clip=='legacy' and 748<=f<=750):
                ns,l=self_intersections(*body)
                bg.append(dict(clip=clip,frame=f,body_self=ns,body_intersection_mm=l))
            for k,m in meshes.items():
                t,n=tbl[k];ar=area(m.p[m.t])
                for stage in ('E0','E1','E2'):
                    key=f'{stage}_{k}';Y0=x[k] if stage=='E0' else x[k]+dx[key][i]
                    y=np.ascontiguousarray(Y0[m.ix])
                    delta=(y-A[k][i,m.ix])@R[i,1]
                    data=sample_depth(y,m,body)
                    ns,l=self_intersections(y,t,n,refit(y,t,n))
                    ratio=length(y,m.e)/m.d;ang=abs(np.degrees(signed(y,m.h)));rel=area(y[m.t])/np.maximum(ar,1.e-10)
                    pos,vel,base=hist.get(key,(None,None,None))
                    v=delta-pos if pos is not None else None
                    a=v-vel if vel is not None else None
                    hist[key]=(delta,v,y)
                    def peak(u):return float(norm(u).max()) if u is not None else ''
                    def q95(u):return float(np.percentile(norm(u),95)) if u is not None else ''
                    rows.append(dict(clip=clip,frame=f,side=k,stage=stage,**data,nonadjacent_pairs=ns,self_total_mm=l,
                        stretch_max=ratio.max(),stretch_p95=np.percentile(ratio,95),min_area_ratio=rel.min(),
                        max_area_ratio=rel.max(),area_lt01=int((rel<.1).sum()),fold90=int((ang>90).sum()),fold150=int((ang>150).sum()),
                        largest_angle=ang.max(),delta1_peak=peak(v),delta1_p95=q95(v),delta2_peak=peak(a),delta2_p95=q95(a)))
            if i>0:
                bh=scene((0,),{0:(X[0][i]+X[0][i-1])*500})
                for k,m in meshes.items():
                    for stage in ('E0','E1','E2'):
                        val=(X[k][i]+X[k][i-1])*500
                        if stage!='E0':val+=(dx[f'{stage}_{k}'][i]+dx[f'{stage}_{k}'][i-1])*.5
                        d=query(np.ascontiguousarray(val[m.ix]),*bh,125.,True)[:,0]
                        half.append(dict(clip=clip,frame=f-.5,side=k,stage=stage,vertex_depth_mm=max(0.,-d.min()),inside=int((d<0).sum())))
        print(clip,'elapsed',round(time.perf_counter()-t0,2),'s',flush=True)
        del X,Y
    for name,r in [('local',rows),('body_checks',bg),('half',half)]:csvout(out/(name+'.csv'),r)
    print('Quality time',time.perf_counter()-t0,flush=True)
if __name__=='__main__':
    trial(P/(sys.argv[1] if len(sys.argv)>1 else 'results'))

