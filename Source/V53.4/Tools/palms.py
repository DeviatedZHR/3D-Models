"""V53.4 X1. Missing palms reconstructed directly from the six locked rims per side.

Inputs in mm. Coordinate frame: D (back-of-hand), U (toward little finger),
L (along hand axis). All patch indices reference the original q or its appendage.
No source positions, triangles, normals, or UVs are mutated.
"""
import numpy as np

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-12)

def smooth(x):
    a=np.clip(x,0.,1.)
    return a*a*(3.-2.*a)

def bell(x,c,w):
    return np.exp(-((x-c)/w)**2)

def rims(q,G):
    _,i,x=np.unique(q.round(2),axis=0,return_index=True,return_inverse=True)
    f=i[x.reshape(-1)][G]
    E=np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel()))
    e,idx,c=np.unique(np.sort(E,axis=1),axis=0,return_index=True,return_counts=True)
    boundary=E[idx[c==1]]
    boundary=boundary[(np.abs(q[boundary,0])>320).all(1)]
    nxt=dict(boundary)
    todo=set(nxt)
    loops=[]
    while todo:
        li=[todo.pop()]
        while nxt[li[-1]] in todo:
            li.append(nxt[li[-1]]);todo.remove(li[-1])
        assert nxt[li[-1]]==li[0]
        loops.append(np.array(li))
    return loops

def tube(points,faces,a,b,align=True):
    """Advance both rails with the shorter diagonal. Unequal loop sizes use
    a shortest path over all monotone triangulations of the cut annulus."""
    p=np.array([points[i] for i in a]);t=np.array([points[i] for i in b])
    n,m=len(p),len(t)
    if align and n==m:
        P=unit(p-p.mean(0));T=unit(t-t.mean(0))
        shift=np.argmax([(P*np.roll(T,i,axis=0)).sum() for i in range(m)])
        b=np.roll(b,shift);t=np.roll(t,shift,axis=0)
    if n==m:
        for k in range(n):
            i,j=a[k-1],a[k];r,s=b[k-1],b[k]
            if np.linalg.norm(p[k-1]-t[k])<np.linalg.norm(p[k]-t[k-1]):
                faces.extend([(i,j,s),(i,s,r)])
            else:
                faces.extend([(i,j,r),(j,s,r)])
        return
    # Evaluate a seam starting at the nearest pair of vertices.
    i,j=np.unravel_index(np.linalg.norm(p[:,None]-t,axis=2).argmin(),(n,m))
    a=np.roll(a,-i);b=np.roll(b,-j);p=np.roll(p,-i,axis=0);t=np.roll(t,-j,axis=0)
    cost=np.full((n+1,m+1),np.inf);cost[0,0]=0.
    take=np.zeros_like(cost,bool)
    for i in range(n+1):
        for j in range(m+1):
            if not (i or j):continue
            x=cost[i-1,j] if i else np.inf;y=cost[i,j-1] if j else np.inf
            cost[i,j]=min(x,y)+np.sum((p[i%n]-t[j%m])**2)
            take[i,j]=x<y
    i=n;j=m
    while i or j:
        if take[i,j]:faces.append((a[i-1],a[i%n],b[j%m]));i-=1
        else:faces.append((a[i%n],b[j%m],b[j-1]));j-=1

def orient(f,original):
    # Match every open edge in the opposite orientation, including reflected hand.
    fixed={}
    for tri in original:
        for i,j in zip(tri,(tri[1],tri[2],tri[0])):
            e=(min(i,j),max(i,j))
            if e in fixed:del fixed[e]
            else:fixed[e]=(i<j)
    adj={};sign=np.zeros(len(f),int);todo=[]
    nb=[[] for _ in f]
    for k,tri in enumerate(f):
        for i,j in zip(tri,(tri[1],tri[2],tri[0])):
            e=(min(i,j),max(i,j))
            if e in fixed:
                s=1 if (i<j)!=fixed[e] else -1
                if sign[k]:assert sign[k]==s
                sign[k]=s;todo.append(k)
            elif e in adj:
                v,prev=adj.pop(e)
                s=1 if (i<j)!=prev else -1
                nb[k].append((v,s));nb[v].append((k,s))
            else:adj[e]=(k,i<j)
    assert not adj, 'Open patch'
    for k in todo:
        for i,s in nb[k]:
            if not sign[i]:sign[i]=sign[k]*s;todo.append(i)
            else:assert sign[i]==sign[k]*s
    assert np.all(sign)
    f[sign<0]=f[sign<0,::-1]
    return f

def ring(z):
    """Hand sections, dorsal and volar surfaces separated by the two lateral rolls."""
    # Longitudinal position, radial/ulnar edges, centre, dorsal and volar depths.
    table=np.array([[0,-18.1,18.5,.2,14.8,14.0],[8,-18.5,18.7,1.5,14.5,13.1],
        [14,-19.1,19.4,2.3,14.0,12.6],[20,-20.0,20.2,2.7,13.7,12.0],
        [26,-21.0,21.6,2.8,13.3,11.5],[34,-23.2,23.2,2.8,12.7,11.4],
        [42,-24.8,24.7,2.8,11.9,11.1],[50,-25.4,26.6,2.6,11.4,10.6],
        [60,-25.5,29.1,2.3,10.8,10.2],[70,-25.2,31,2.0,10.0,10.1],
        [77,-25.1,32.1,1.6,9.5,9.6],[84,-25.4,32.7,1.2,8.7,8.9]])
    lo,hi,c,d,v=[np.interp(z,table[:,0],row) for row in table.T[1:]]
    # Four finger rays, three rails each. Keeping the 4x3 spacing at the web
    # yields twelve vertices around each finger with no branch singularities.
    i=np.arange(13);u=(i-6)/6.
    h=smooth((z-12)/53.)
    s=(1-h)*np.sin(u*1.236)+h*(.933*u+.022*np.sin(np.pi*u))
    y=lo+(hi-lo)*(.5+.5*s)
    # Distal knuckles lie on an arc. The palm is cupped toward the little finger.
    curve=h*(1.20-.7*u-4.15*np.maximum((u+.18)/1.18,0.)**2)
    edge=(1-h)*np.cos(u*1.236)+h*np.sqrt(np.maximum(0.,1-.55*np.abs(u)**5))
    back=c+curve+edge*d
    inside=c+curve-edge*v
    # Thenar and hypothenar pads, shallow central hollow and proximal transverse fold.
    inside-=bell(u,-.65,.39)*bell(z,43.,21.)*6.9
    inside-=bell(u,.66,.32)*bell(z,49.,22.)*3.15
    inside+=bell(u,.12,.41)*bell(z,54.,20.)*1.7
    inside+=bell(z,20.,3.)*(.72-.15*u)
    back+=bell(u,.89,.19)*bell(z,18.,5.)*1.05
    ray=.5-.5*np.cos(2*np.pi*i/3.)
    back+=(ray-.30)*(.90*bell(z,56.,20.)+2.15*bell(z,76.,7.))
    inside-=(ray-.34)*1.77*bell(z,77.,7.)
    # Shallow oblique palmar crease and distinct radial and ulnar styloids.
    inside+=.76*bell(z,69.-u*5.,4.1)*bell(u,.17,.84)
    back+=.62*bell(z,16.,5.5)*bell(u,-.81,.24)
    # Bias the palm side toward the web and dip the final web at each cleft.
    crown=bell(z,84.,10.)
    dz=-(u**2*2.4+1.15*u)*smooth((z-57.)/25.)
    zz=z+dz
    A=np.c_[back,y,zz-1.4*crown]
    B=np.c_[inside,y,zz+.55*crown]
    start=np.array([[c+curve[-1]+1.8,hi,zz[-1]-.73*crown],
                    [c+curve[-1]-2.1,hi,zz[-1]+.10*crown]])
    end=np.array([[c+curve[0]-2.3,lo,zz[0]+.10*crown],
                  [c+curve[0]+1.8,lo,zz[0]-.73*crown]])
    return np.vstack([A,start,B[::-1],end])
def relax(p,faces,n):
    """Smooth interior rails with fixed contacts, progressively rounded webs."""
    f=np.asarray(faces,dtype=int)
    ed=np.unique(np.sort(np.column_stack([f.ravel(),np.roll(f,-1,axis=1).ravel()]),axis=1),axis=0)
    ed=np.vstack([ed,ed[:,::-1]])
    ed=ed[ed[:,0]>=n]
    I,J=ed.T
    W=1./np.maximum(np.linalg.norm(p[I]-p[J],axis=1),.001)
    W/=np.bincount(I,weights=W,minlength=len(p))[I]

    x,y,z=p.T.copy()
    thumb=bell(y,-20.,17)*bell(z,44.,19.)*smooth((7-x)/10)
    web=bell(z,86.,6)*np.maximum.reduce([bell(y,c,4.) for c in (-11.,4.,19.)])
    side=bell(abs(y),24.,12.)*bell(z,54.,32.)
    arm=bell(z,11.,10.)
    influence=.14+.68*thumb+.23*side+.12*arm+.58*web
    influence=np.minimum(influence,.94)
    influence[:n]=0.
    def lap(a):
        b=np.zeros_like(p);np.add.at(b,I,a[J]*W[:,None])
        return b-a
    for i in range(10):
        dp=lap(p)
        p+=influence[:,None]*dp
        p-=influence[:,None]*lap(p)*(.76-.51*thumb-.25*web)[:,None]
    # Roll the web across the common edge to avoid pinched or knife-like joins.
    fold=bell(z,86.,2.)*np.maximum.reduce([bell(y,c,2.) for c in (-11.,4.,19.)])*bell(x,1.,7.)
    fold[:n]=0.
    dp=lap(p)
    p+=fold[:,None]*dp*.74
    fold=bell(z,86.,4.)*np.maximum.reduce([bell(y,c,3.) for c in (-11.,4.,19.)])*bell(x,1.,8.)
    fold[:n]=0.
    for step in range(18):
        p+=lap(p)*fold[:,None]*.5
    return p

def single(q,loops,side):
    base=np.array([400.,3.,1023.])
    flip=np.array([side,1.,1.])
    frame=unit(np.array([[.872,0.,.49],[0.,1.,0.],[.49,0.,-.872]]))
    pos=(q*flip-base)@frame.T
    points=list(pos);faces=[]
    def values(ids):
        return np.array([points[i] for i in ids])
    def add(a):
        begin=len(points);points.extend(a)
        return np.arange(begin,len(points))
    def ccw(ids,axis):
        r=values(ids);p=r-r.mean(0)
        return ids if np.cross(p,np.roll(p,-1,axis=0)).sum(0)@axis>0 else ids[::-1]
    def align(a,b):
        A=unit(values(a)-values(a).mean(0));B=unit(values(b)-values(b).mean(0))
        return np.roll(b,np.argmax([(A*np.roll(B,j,axis=0)).sum()for j in range(len(b))]))
    ll=sorted((i for i in loops if (side*q[i,0]).mean()>330),key=lambda i:q[i,1].mean())
    wrist=next(i for i in ll if len(i)==9)
    thumb,*fingers=[i for i in ll if len(i)==12]
    assert len(fingers)==4
    wrist=ccw(wrist,[0,0,1])
    # Taper wrist from the original nine-point end ring, switching to finer
    # circumferential sampling in two steps before the longitudinal hand rails.
    last=wrist
    for z in (6.,12.):
        angle=np.arange(18)*np.pi/9.
        a=np.c_[(14.4-.08*z)*np.cos(angle)+.16*z,
                (18.55+.04*z)*np.sin(angle),z-(2.-.08*z)*np.cos(angle)]
        new=add(a);tube(points,faces,last,new);last=new
    layers=[17.,22.,27.,32.,37.5,43.,48.5,54.,59.,64.,69.,74.,79.,84.]
    bands=[add(ring(z))for z in layers]
    tube(points,faces,last,bands[0])
    j0,j1=3,7
    s0,s1=25,29
    for j,(a,b) in enumerate(zip(bands,bands[1:])):
        for i in range(len(a)):
            if j0<=j<j1 and s0<=i<s1:continue
            k=(i+1)%len(a)
            p0,p1,p2,p3=a[i],a[k],b[k],b[i]
            if np.linalg.norm(points[p0]-points[p2]) < np.linalg.norm(points[p1]-points[p3]):
                faces.extend([(p0,p1,p2),(p0,p2,p3)])
            else:faces.extend([(p0,p1,p3),(p1,p2,p3)])
    hole=np.r_[bands[j0][s0:s1], [l[s1] for l in bands[j0:j1]],
               bands[j1][s0+1:s1+1][::-1],[l[s0] for l in bands[j0+1:j1+1][::-1]]].astype(int)
    # Thenar pad wraps around the thumb metacarpal. Gradually pivot the
    # branch into the precise oblique contact plane of the original thumb.
    c=pos[thumb].mean(0);n=unit(np.array([-.53,-.33,.75]))
    thumb=ccw(thumb,n)
    last=hole
    for k,(center,axis,rad,rv,num) in enumerate([
        ((-9.6,-25.5,47.5),(-.62,-.75,.31),10.8,11.8,16),
        ((-11.9,-29.1,52.6),(-.53,-.67,.54),9.4,10.1,16),
        ((-14.0,-31.9,58.3),(-.42,-.51,.74),8.7,8.8,12),
        ((-16.0,-34.2,64.2),(-.38,-.40,.83),7.9,7.9,12),
        ((-18.0,-36.1,69.6),(-.42,-.32,.84),7.3,7.3,12)]):
        normal=unit(np.array(axis));u=unit(np.cross([0.,0.,1.],normal));v=np.cross(normal,u)
        ang=np.arange(num)*2*np.pi/num
        new=add(center+np.cos(ang[:,None])*rad*u+np.sin(ang[:,None])*rv*v)
        tube(points,faces,last,new);last=new
    target=align(last,thumb)
    r=values(target)
    new=add(.49*values(last)+.51*r-.2*n)
    tube(points,faces,last,new,False);tube(points,faces,new,target,False)
    # Three shared dorsal-to-volar bridges divide one palm into four openings.
    a=bands[-1]
    web=[a[[29,28]]]
    for j in [3,6,9]:
        top=points[a[j]];bottom=points[a[27-j]]
        center=(top+bottom)*.5
        crosspos=np.array([.34*top+.66*center,.34*bottom+.66*center])
        crosspos[:,2]+=np.array([2.55,2.00])
        web.append(add(crosspos))
    web.append(a[[13,14]])
    for i,tip in enumerate(fingers):
        k=i*3
        root=np.r_[a[k:k+4],web[i+1],a[24-k:28-k],web[i][::-1]]
        tip=align(root,ccw(tip,[0,0,1]))
        R=values(root);T=values(tip)
        cr=R.mean(0);ct=T.mean(0)
        ar=unit((R-cr)[:,:2]);at=unit((T-ct)[:,:2])
        xx=[.12,.24,.18,.095][i];yy=[.16,.19,.25,.21][i]
        last=root
        for t in [.107,.235,.40,.61,.78,.91]:
            # Smooth transition from common webs, through proximal knuckles,
            # to the gloved section boundary. Bias the new joints toward the
            # palm just enough to continue the direction of the distal digit.
            center=cr*(1-t)+ct*t
            center[:2]-=np.array([xx,yy])*((ct[2]-cr[2])*t*t*(1-t))
            radial=unit(ar*(1-t)+at*t)
            scale=np.array([6.55,6.64,6.35,5.65])[i]
            rho=scale+.42*bell(t,.21,.33)-.12*bell(t,.78,.18)
            xy=radial*rho
            xy+=((R-cr)[:,:2]-ar*rho)*(1.-smooth(t/.41))
            xy+=((T-ct)[:,:2]-at*rho)*smooth((t-.48)/.52)
            rz=(R-cr)[:,2]*(1-t)**1.65+(T-ct)[:,2]*smooth(t)
            new=add(center+np.c_[xy,rz])
            tube(points,faces,last,new,False);last=new
        tube(points,faces,last,tip,False)
    p=relax(np.array(points),faces,len(q))
    return (p[len(q):]@frame+base)*flip,np.asarray(faces,int)

def patch(q,G):
    """Return new_vertices [N,3] in mm and whole-index new_triangles [K,3].

    Input q is the X1 F000 vertex table and G its skin faces. As in mapx.py
    duplicated chart intersections are identified at 0.01 mm only to map
    their indices. All generated coordinates use their original precision.
    """
    q=np.asarray(q,dtype=np.float64)
    G=np.asarray(G,dtype=np.int64)
    loops=rims(q,G)
    assert len(loops)==12
    a,fa=single(q,loops,1)
    b,fb=single(q,loops,-1)
    fb[fb>=len(q)]+=len(a)
    _,i,x=np.unique(q.round(2),axis=0,return_index=True,return_inverse=True)
    original=i[x.reshape(-1)][G]
    f=orient(np.vstack([fa,fb]),original)
    # Remove interior guide points from the rectangular thumb aperture.
    w=np.vstack([a,b]); mask=f>=len(q)
    used=np.unique(f[mask]-len(q))
    f[mask]=np.searchsorted(used,f[mask]-len(q))+len(q)
    w=w[used]
    assert np.isfinite(w).all() and f.max()==len(q)+len(w)-1
    assert np.array_equal(np.unique(f[~mask]),np.sort(np.concatenate(loops)))
    return w,f

