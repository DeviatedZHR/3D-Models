"""X1 lower trunk. The patch is added to the exposed-skin shell in world mm.
Only referenced, quantized seam IDs are used as anchors. No existing point moves.
"""
import numpy as np

def _weld(q,G):
    ids=np.unique(G)
    _,idx,inv=np.unique(q[ids].round(4),axis=0,return_index=True,return_inverse=True)
    byid=np.full(len(q),-1,int)
    byid[ids]=ids[idx][inv.ravel()]
    return byid[G]

def _rims(q,f):
    e=np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel()))
    _,idx,n=np.unique(np.sort(e,axis=1),axis=0,return_index=True,return_counts=True)
    edges={a:b for a,b in e[idx[n==1]]}
    rims={}
    while edges:
        i=next(iter(edges))
        ids=[]
        while i in edges:
            ids.append(i); i=edges.pop(i)
        v=q[ids];x,y,z=v.mean(0)
        if len(ids)==42 and 1010<z<1035 and abs(x)<5:
            rims[0]=np.roll(ids,-v[:,1].argmin())
        if len(ids)==24 and 888<z<912 and 78<abs(x)<103:
            # Inner front landmark on each original thigh ring. Advance towards the anterior side.
            sg=int(np.sign(x))
            start=((v-[sg*22,-35,872])**2).sum(1).argmin()
            rims[sg]=np.asarray(ids)[(start-sg*np.arange(24))%24]
    if set(rims)!={-1,0,1}: raise ValueError("X1 waist and proximal thigh rings required")
    return rims

# Across the curved under-panel, each row goes from centre to a proximal rim.
# The rear row is shallower to match the horizontal turn already built into X1.
_UNDER=np.array([
    [[0,-39,897],[10.8,-38.8,894],[19.5,-36,885]],
    [[0,-13,891],[9,-12.0,889],[15.2,-10,881]],
    [[0,12,889],[8.3,12.5,887],[14.6,13.1,882]],
    [[0,36,888],[8.5,36.0,886],[15.6,36,883]],
    [[0,65,887],[6.9,65.0,885.7],[13.3,65,882.0]]
])
# Waist seam parameter for the 27 control columns. End columns are shared by
# both sides. The crowded posterior waist seam gets its own transition row.
_KNOT=np.array([0,.55,1.1,1.65,2.25,3,3.8,4.65,5.45,6.3,7,8,9,10,11,12,13,
                14,15,15.7,16.35,17.0,17.65,18.25,18.88,19.7,21])
# Cubic handles, from the leg seam up and the waist seam down.
_LOW=np.array([
    [0,-46,15],[1,-44,15],[3,-38,24],[9,-24,33],[7,-7,39],[6,0,39],
    [3,2,40],[0,2,39],[-4,2,36],[-8,0,34],[-10,-2,33],[-9,-2,34],
    [-9,-2,34],[-10,1,33],[-10,3,34],[-10,5,35],[-10,9,38],
    [-11,12,41],[-12,14,42],[-12,18,44],[-11,20,46],[-9,27,47],
    [-6,35,42],[-2,40,32],[-1,42,29],[0,42,26],[0,42,25]],float)
_HIGH=np.array([
    [0,6,-36],[0,7,-36],[0,7,-37],[0,8,-39],[1,8,-40],[1,5,-40],
    [2,1,-40],[4,-3,-39],[5,-5,-38],[7,-2,-37],[8,1,-36],[8,4,-35],
    [8,5,-35],[10,6,-34],[12,8,-35],[13,11,-37],[14,15,-39],
    [15,20,-41],[14,27,-43],[12,32,-45],[9,36,-46],[5,37,-47],
    [3,35,-48],[2,30,-49],[1,27,-49],[1,25,-49],[0,24,-49]],float)

def _fair(v,f,F,n,loops=2,hold=.03,edge=.06,seam=3.,curve=0.):
    # One scalar row per hinge. The sum of two opposite unit heights
    # is zero for a flat pair. Include old triangles for tangent constraints,
    # then eliminate all original vertices (zero displacement by construction).
    tri=np.vstack((f,F))
    keep=np.any(np.isin(tri,np.unique(F)),axis=1)
    tri=tri[keep]
    rot=np.concatenate([np.roll(tri,k,axis=1) for k in range(3)])
    d={(a,b):c for a,b,c in rot}
    hinges=np.asarray([(a,b,c,d[b,a]) for (a,b),c in d.items()
                       if a<b and (b,a) in d and max(a,b,c,d[b,a])>=n],int)
    adj=hinges[:,:2]
    isrim=np.all(adj<n,axis=1)
    m=len(v)-n
    p=v.copy()
    def assemble(eq,rows,vals,h0):
        # Solve in displacement from initial seed, independently in XYZ.
        bad=rows<n
        delta=(vals[:,:,None]*v[rows]).sum(1) if h0 else 0.
        valid=np.where(bad,0,vals)
        ids=np.maximum(0,rows-n)
        for j in range(rows.shape[1]):
            a=ids[:,j]
            if h0:np.add.at(eq[1],a,-valid[:,j,None]*delta)
            for k in range(rows.shape[1]):
                np.add.at(eq[0],(a,ids[:,k]),valid[:,j]*valid[:,k])
    for _ in range(loops):
        a,b,c,d=p[hinges.T]
        e=b-a
        le=np.linalg.norm(e,axis=1)
        def op(x):
            t=((x-a)*e).sum(1)/(le*le)
            h=np.maximum(np.linalg.norm(x-a-t[:,None]*e,axis=1),.5)
            return t,h
        tc,hc=op(c);td,hd=op(d)
        w=np.sqrt(le/(hc+hd)*np.where(isrim,seam,1))
        if curve:
            h1=(c-a-e*tc[:,None])/hc[:,None]
            h2=(d-a-e*td[:,None])/hd[:,None]
            w*=np.sqrt(1+curve*np.sum((h1+h2)**2,axis=1))
        vals=np.stack(((tc-1)/hc+(td-1)/hd,-tc/hc-td/hd,1/hc,1/hd),1)*w[:,None]
        lhs=np.eye(m)*hold/16**2
        rhs=np.zeros((m,3))
        assemble((lhs,rhs),hinges,vals,True)
        assemble((lhs,rhs),adj,np.array([[1,-1]])*np.sqrt(edge)/le[:,None],False)
        p[n:]=v[n:]+np.linalg.solve(lhs,rhs)
    return p

def _balance(v,F,n,steps=4):
    # Equalise local triangle size tangentially, preserving the authored profile.
    a,b,c=F.T
    i,j=np.vstack((F.ravel(),np.roll(F,1,axis=1).ravel()))
    i=i-n;j=j-n
    p=v.copy()
    for it in range(steps):
        u=np.zeros_like(p[n:])
        dx=p[j+n]-p[i+n]
        w=np.linalg.norm(dx,axis=1)**.20
        w=np.where((i<0)|(j<0),.42*w,w)
        keep=i>=0
        np.add.at(u,i[keep],(w[:,None]*dx)[keep])
        u/=np.maximum(np.bincount(i[keep],w[keep],minlength=len(u)),1e-4)[:,None]
        sn=np.cross(p[b]-p[a],p[c]-p[a])
        nor=np.zeros_like(u)
        np.add.at(nor,i[keep],sn.repeat(3,axis=0)[keep])
        nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1e-8)
        u-=nor*(u*nor).sum(1,keepdims=True)
        p[n:]+=.32*u
    return p

def _condition(v,f,F,n,steps=165):
    """Limit extreme hinge angles and lift the quality floor near the arch."""
    keep=np.any(np.isin(f,np.unique(F)),axis=1)
    T=np.vstack((F,f[keep]))
    edges={(a,b):j for j,t in enumerate(T) for a,b in zip(t,t[[1,2,0]])}
    ij=np.asarray([(j,edges[b,a]) for (a,b),j in edges.items() if j<len(F) and j<edges[b,a]])
    i,j=ij.T; m=len(F)
    scale=np.where(j>=m,5.,1.)
    p=v.copy()
    def energy(p):
        a,b,c=p[T.T]
        u=b-a;w=c-a
        cp=np.cross(u,w); area=np.linalg.norm(cp,axis=1)
        no=cp/area[:,None]
        gap=1-(no[i]*no[j]).sum(1)
        cost=np.sum((scale*gap)**3)
        gn=np.zeros_like(no)
        k=-3*gap**2*scale**3
        np.add.at(gn,i,k[:,None]*no[j])
        np.add.at(gn,j,k[:,None]*no[i])
        h=(gn-no*(no*gn).sum(1,keepdims=True))/area[:,None]
        denom=(u*u+w*w+(w-u)**2).sum(1)
        quality=2*np.sqrt(3)*area/denom
        dev=np.minimum(quality-.73,0.);dev[m:]=0.
        cost+=.2*(dev**2).sum()
        fac=.4*dev*quality
        h+=no*(fac/area)[:,None]
        g1=np.cross(w,h)-(fac/denom)[:,None]*(4*u-2*w)
        g2=np.cross(h,u)-(fac/denom)[:,None]*(4*w-2*u)
        g=np.zeros_like(p)
        for a,r in zip(T.T,(-g1-g2,g1,g2)):np.add.at(g,a,r)
        bias=p[n:]-v[n:]
        return cost+.0003*(bias*bias).sum(),g[n:]+.0006*bias
    val,grad=energy(p)
    rate=1.
    for _ in range(steps):
        pp=p.copy();pp[n:]-=rate*grad
        new,g=energy(pp)
        if new<val:
            p,val,grad=pp,new,g;rate*=1.22
        else:rate*=.45
    return p

def patch(q,G):
    """Return only new XYZ points and their faces, with global indices.
    Inputs are the X1 F000 point array (mm) and the original skin subset G.
    Boundary indices use the first referenced ID at coincident UV seams.
    """
    q=np.asarray(q,float)
    f=_weld(q,np.asarray(G))
    rims=_rims(q,f)
    v=list(q);tri=[]
    def add(a):
        v.append(np.asarray(a,float)); return len(v)-1
    def stitch(a,b,sg):
        # Minimise diagonal length while matching every waist and thigh edge.
        x,y=np.asarray([v[i] for i in a]),np.asarray([v[i] for i in b])
        d=np.linalg.norm(x[:,None]-y[None,:],axis=-1)
        cost=np.full((len(x)+1,len(y)+1),1e12);cost[0,1]=0
        for i in range(len(x)):
            for j in range(len(y)):
                cost[i+1,j+1]=d[i,j]+min(cost[i,j+1],cost[i+1,j])
        i,j=len(x)-1,len(y)-1
        while i+j:
            if cost[i,j+1]<cost[i+1,j]:
                t=(a[i-1],a[i],b[j]); i-=1
            else:
                t=(a[i],b[j],b[j-1]); j-=1
            tri.append(t if sg>0 else t[::-1])
    # Stagger the two interior courses against the four long uncut thigh edges.
    # The central panel has an extra column per side, blended into the first row.
    bridge=np.empty((9,3,3));bridge[::2]=_UNDER
    bridge[1::2]=(_UNDER[:-1]+_UNDER[1:])*.5
    mid=[add(a[0]) for a in bridge]
    shared={}
    for sg in (1,-1):
        mirror=np.array([sg,1,1])
        leg=rims[sg]
        panel=[mid]
        extra=(bridge[:,1]*.45+bridge[:,2]*.55)
        extra[:,2]+=1.
        for line in (bridge[:,1]*.8+bridge[:,0]*.2, extra, bridge[[0,1,3,5,7,8],2]):
            panel.append([add(pt*mirror) for pt in line])
        panel.append(list(leg[[0,23,22,21,20]]))
        for a,b in zip(panel,panel[1:]):stitch(a,b,sg)
        bottom=[col[0] for col in panel[:-1]]+list(leg[:21])+[col[-1] for col in panel[-2::-1]]
        top=rims[0][(sg*np.arange(22))%42]
        base=np.asarray([v[k] for k in (bottom[:2]+bottom[3:-3]+bottom[-2:])])
        waist=np.stack([np.interp(_KNOT,np.arange(22),col) for col in q[top].T],1)
        last=bottom
        for j in range(1,8):
            t=j/8;r=1-t
            pts=r**3*base+3*t*r*r*(base+mirror*_LOW)+3*r*t*t*(waist+mirror*_HIGH)+t**3*waist
            row=[]
            for k,p in enumerate(pts):
                if k in (0,26):
                    if sg==1: shared[j,k]=add(p)
                    row.append(shared[j,k])
                else:row.append(add(p))
            stitch(last,row,sg)
            last=row
        stitch(last,top,sg)
    pts=np.array(v);tri=np.asarray(tri,np.int32)
    pts=_fair(pts,f,tri,len(q),loops=1)
    pts=_balance(pts,tri,len(q))
    pts=_fair(pts,f,tri,len(q),loops=3,seam=7.,curve=2.)
    pts=_condition(pts,f,tri,len(q))
    # Pair-of-pants topology: 2N + |boundary| - 2*Euler, Euler = -1.
    if len(tri)!=2*(len(pts)-len(q))+92 or not np.isfinite(pts[len(q):]).all():
        raise RuntimeError("Invalid X1 lower trunk patch")
    return pts[len(q):],tri

