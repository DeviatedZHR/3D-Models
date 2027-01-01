"""V53.4 | Repair only the missing lower-limb skin of the unposed X1 shell.
All coordinates are mm. Never write q or G. Leave the two upper pelvic seams open.
"""
from pathlib import Path
import numpy as np
from shell import weld, loops

def _zip(p,a,b):
    """Oriented, closed, minimum-aspect triangulation between two real boundaries."""
    a=a[::-1]
    A=p[a]
    b=np.roll(b,-np.argmin(np.linalg.norm(p[b]-A[0],axis=1)))
    A=p[np.r_[a,a[0]]]
    B=p[np.r_[b,b[0]]]
    n,m=len(a),len(b)
    # Side length and triangle aspect regularization avoids arbitrary diagonal twists.
    def cost(e,h):
        w=np.cross(e,h)
        return (np.sum(e*e,axis=2)+np.sum(h*h,axis=2)+np.sum((e-h)**2,axis=2))/np.maximum(np.linalg.norm(w,axis=2),1.e-9)
    c=cost(np.diff(A,axis=0)[:,None,:],B[None,:,:]-A[:-1,None,:])
    d=cost(np.diff(B,axis=0)[None,:,:],A[:,None,:]-B[None,:-1,:])
    score=np.full((n+1,m+1),1.e15)
    way=np.zeros_like(score,bool)
    score[0,0]=0.
    for i in range(n+1):
        for j in range(m+1):
            if not (i or j):continue
            x=score[i-1,j]+c[i-1,j] if i else 1.e15
            y=score[i,j-1]+d[i,j-1] if j else 1.e15
            score[i,j]=min(x,y)
            way[i,j]=x<y
    i,j=n,m
    tri=[]
    while i or j:
        if way[i,j]:
            tri.append([a[i-1],a[i%n],b[j%m]])
            i-=1
        else:
            tri.append([a[i%n],b[j%m],b[j-1]])
            j-=1
    return np.asarray(tri,int)

def _foot():
    """Recover S1's welded skin last, retaining a single 30-vertex upper seam."""
    with np.load(Path(__file__).resolve().parents[2]/'V53.3/Temp/S1.npz') as s:
        p=s['v'][0].astype(float)
        t=s['f']
        valid=(p[:,0]>0)&(p[:,2]<165)&(s['ids'][s['part']]=='0972')
        f=weld(p,t[valid[t].all(1)],5)[0]
    ids,iv=np.unique(f,return_inverse=True)
    p=p[ids]
    f=iv.reshape(f.shape)
    ring,=loops(f)
    # Retain the sole pitch and raised heel of the last. Give the inside a higher
    # longitudinal arch and the toes a fuller dorsal contour than the shoe insert.
    x,y,z=p.T.copy()
    g=lambda t:np.exp(-t*t)
    side=np.tanh((x-75.)/13.)
    foot=g((z-43)/29)
    p[:,0]+=foot*(4.6*g((y+105)/39)*side-2.7*g((y+139)/23)+1.8*g((y+34)/29)*(1-side))
    p[:,2]+=4.8*g((z-31)/18)*g((y+37)/37)*(1-side)*.55+3.7*g((z-47)/12)*g((y+123)/36)
    p[:,2]+=2.1*g((z-67)/18)*g((y+66)/35)*g((x-68)/14)
    # Offset medial and lateral malleoli at distinct heights, taper to Achilles.
    p[:,0]+=side*(3.0*g((z-111+side*6)/14)*g((y-16-side*3)/14)-2.65*g((y-42)/12)*g((z-104)/31))
    p[:,1]+=2.1*g((x-76)/8.2)*g((y-48)/15)*g((z-103)/28)
    # Heel-to-toe arch and soft shoe-last toe. Preserve the plantar bearing
    # surface while rounding the forefoot and lifting the dorsum.
    toe=g((y+145)/27)
    p[:,0]+=toe*(3.8*np.tanh((x-71)/10)-1.3)
    p[:,1]-=toe*(1.0+1.7*g((x-59)/12)+.9*np.tanh((x-71)/9)**2)
    p[:,2]+=toe*5.2*g((z-40)/8)+4.1*g((z-34)/13)*g((y+28)/37)*(1-side)*.50
    # Reduce last-specific angular transitions at the underside of the forefoot.
    i=f.ravel()
    j=np.roll(f,1,axis=1).ravel()
    amt=(.34*g((z-34)/17)*g((y+123)/40)+.12*g((z-56)/26)*g((y-30)/28))[:,None]
    for _ in range(2):
        avg=np.zeros_like(p)
        np.add.at(avg,i,p[j])
        p+=amt*(avg/np.maximum(1,np.bincount(i,minlength=len(p)))[:,None]-p)
    # Replace the 40-spoke plantar fan with transverse rails across the arch.
    hub=np.bincount(f.ravel()).argmax()
    mask=(f==hub).any(1)
    rim,=loops(f[mask])
    rim=np.roll(rim,-np.argmin(p[rim,1]))
    assert len(rim)==40
    tris=[]
    prev=[rim[0]]
    for k in range(1,21):
        if k==20:
            row=[rim[20]]
        else:
            count=2 if k in (1,19) else 3 if k in (2,3,17,18) else 5
            row=[rim[k]]
            for j in range(1,count-1):
                u=j/(count-1)
                v=p[rim[k]]*(1-u)+p[rim[-k]]*u
                v[2]-=4*u*(1-u)*(.55+1.15*g((v[1]+101)/32)+.82*g((v[1]-5)/24))
                if k==10 and j==2:
                    p[hub]=v
                    row.append(hub)
                else:
                    row.append(len(p))
                    p=np.vstack([p,v])
            row.append(rim[-k])
        i=j=0
        while i<len(prev)-1 or j<len(row)-1:
            if j<len(row)-1 and (i==len(prev)-1 or (j+.5)/(len(row)-1)<(i+.5)/(len(prev)-1)):
                tris.append([prev[i],row[j],row[j+1]])
                j+=1
            else:
                tris.append([prev[i],row[j],prev[i+1]])
                i+=1
        prev=row
    f=np.vstack([f[~mask],tris])
    return p,f,ring

def _shin(p0,p1):
    """Blend the X1 gastroc section into the finer ankle section with matched tangents."""
    # center, width/depth radii, sample count. Z decreases from knee to ankle.
    profiles=[(337,91.0,33.0,41.1,45.0,16),(319,89.8,31.6,39.7,43.3,18),
              (301,88.4,30.0,37.5,41.2,20),(283,86.9,28.3,34.7,38.6,22),
              (265,85.2,26.6,31.8,35.7,24),(247,83.3,25.2,29.0,33.0,24),
              (229,81.6,24.1,26.2,30.6,26),(211,79.8,23.1,23.9,28.4,28),
              (193,78.2,22.3,22.2,26.5,28),(175,77.1,21.7,20.9,24.8,30)]
    def shape(p,ang):
        cen=(p.max(0)+p.min(0))/2
        rad=(p.max(0)-p.min(0))/2
        u=(p[:,:2]-cen[:2])/rad[:2]
        a=np.arctan2(u[:,0],-u[:,1])
        return np.column_stack([np.interp(ang,a,x,period=np.pi*2) for x in (u[:,0],u[:,1],p[:,2]-cen[2])])
    for z,x,y,rx,ry,n in profiles:
        a=np.arange(n)*2*np.pi/n
        t=(z-158.92)/(355.56-158.92)
        s=t*t*(3-2*t)
        p=shape(p0,a)*s+shape(p1,a)*(1-s)
        w=4*t*(1-t)
        # Anterior tibial ridge, lateral peroneal plane, posterior tendon.
        p[:,:2]=p[:,:2]*(1-.34*w)+.34*w*np.c_[np.sin(a),-np.cos(a)]
        p[:,0]=p[:,0]*rx+x
        p[:,1]=p[:,1]*ry+y
        p[:,2]+=z
        p[:,1]-=w*1.45*np.exp(-((np.sin(a+.11))/.33)**2)*np.cos(a)
        p[:,0]-=w*1.15*np.sin(a)*np.maximum(-np.cos(a),0)**4
        yield p

def _round_edges(p,f,patch,rings,which):
    """Inset a tangent rail on the missing side of real garment compression marks."""
    p=p.copy()
    idx={tuple(edge):j for j,tri in enumerate(f) for edge in zip(tri,np.roll(tri,-1))}
    face={tuple(edge):j for j,tri in enumerate(patch) for edge in zip(tri,np.roll(tri,-1))}
    def unit(x):
        return x/np.maximum(1e-9,np.linalg.norm(x,axis=-1,keepdims=True))
    def normals(tri):
        a,b,c=p[tri].transpose(1,0,2)
        return unit(np.cross(b-a,c-a))
    out=[]
    mp=np.arange(len(p))
    for k,ring in enumerate(rings[:7]):
        if k not in which: continue
        end=np.roll(ring,-1)
        ed=unit(p[end]-p[ring])
        no=normals(f[[idx[a,b] for a,b in zip(ring,end)]])
        nn=normals(patch[[face[b,a] for a,b in zip(ring,end)]])
        w=.55 if k<3 else .68
        t=np.cross(ed,unit(w*no+(1-w)*nn))
        tangent=unit(t+np.roll(t,1,axis=0))
        normal=unit(w*no+(1-w)*nn)
        axis=unit(normal+np.roll(normal,1,axis=0))
        tangent=unit(tangent-axis*(axis*tangent).sum(1,keepdims=True))
        length=[0,2.0,2.0,2.1,2.1,1.85,1.72][k]
        move=length*tangent
        new=np.arange(len(p),len(p)+len(ring))
        mp[ring]=new
        p=np.vstack([p,p[ring]+move])
        ne=np.roll(new,-1)
        ta=np.c_[end,ring,new]
        tb=np.c_[end,ring,ne]
        pick=(normals(ta)*no).sum(1)>(normals(tb)*no).sum(1)
        out.extend([np.where(pick[:,None],ta,tb),np.where(pick[:,None],np.c_[end,new,ne],np.c_[ring,new,ne])])
        if k>=3:
            # A second, shallower support loop carries the tangent back towards
            # the fill, keeping the compression local instead of bulging outward.
            v=np.cross(ed,unit(.23*no+.77*nn))
            nxt=np.arange(len(p),len(p)+len(ring))
            nnxt=np.roll(nxt,-1)
            mp[ring]=nxt
            p=np.vstack([p,p[new]+unit(v+np.roll(v,1,axis=0))*length*1.08])
            out.extend([np.c_[ne,new,nxt],np.c_[ne,nxt,nnxt]])
    return p,np.vstack([mp[patch],*out])

def patch(q,G):
    f,_,_=weld(q,G,5)
    rings=sorted((i for i in loops(f) if q[i,2].mean()<940 and abs(q[i,0].mean())<200),key=lambda i:q[i,2].mean())
    assert list(map(len,rings))==[14,14,14,21,24,38,31,24,24]
    def start(a,i):
        return np.roll(a,-np.flatnonzero(a==i)[0])
    # Select exactly the intact left knee/thigh cylinder and the short shin fragment.
    mask=np.zeros(len(q),bool)
    mask[np.r_[rings[0],rings[2]]]=True
    while True:
        sel=mask[f].any(1)
        if mask[f[sel]].all(): break
        mask[f[sel]]=True
    p=q.astype(float,copy=True)
    def append(v):
        nonlocal p
        ids=np.arange(len(p),len(p)+len(v))
        p=np.vstack([p,v])
        return ids
    # Re-open the two sides of the narrow strap gap into their original 19+19 rails.
    a=start(rings[5],2975)
    upper=np.r_[a[29:],a[:10]]
    lower=a[10:29][::-1]
    left_strap=np.vstack([np.c_[upper[1:],upper[:-1],lower[:-1]],np.c_[upper[1:],lower[:-1],lower[1:]]])
    left=[_zip(p,rings[1],rings[2]),_zip(p,rings[3],rings[4])]
    foot,ff,fr=_foot()
    b=append(foot)
    top=rings[0]
    for row in _shin(p[top],foot[fr]):
        nxt=append(row)
        left.append(_zip(p,top,nxt[::-1]))
        top=nxt
    left.extend([_zip(p,top,b[fr]),b[ff]])
    left=np.vstack(left)
    # Match the instep and tendon planes to the rising tibial shaft. The
    # smoothing window is confined to reconstructed rings across the ankle.
    edge=np.sort(np.c_[left.ravel(),np.roll(left,-1,axis=1).ravel()],axis=1)
    edge=np.unique(edge,axis=0)
    edge=edge[edge[:,0]>=len(q)]
    i,j=np.vstack([edge,edge[:,::-1]]).T
    fac=.43*np.exp(-((p[:,2]-132)/54)**4)
    fac[(p[:,2]<69)|(p[:,2]>218)]=0.
    for _ in range(3):
        d=p[j]-p[i]
        weight=1./np.maximum(.01,(d*d).sum(1))
        avg=np.zeros_like(p)
        np.add.at(avg,i,d*weight[:,None])
        avg/=np.maximum(1.e-9,np.bincount(i,weights=weight,minlength=len(p)))[:,None]
        p[len(q):,:2]+=fac[len(q):,None]*avg[len(q):,:2]
    # Mirror the whole repaired lower limb, reversing winding. Preserve all source
    # coordinates, including the natural patella / popliteal topology of X1.
    # Two more genuine X1 edge rings survive on the left under the garter.
    ref=np.array([3161,3162,3163,3167,3182,3270,3267,3265,3260,3255,3251,3246,3238,3233,3221,3220,3216,3211,3206,3201,3196,3189,3179,3166,3164])
    take=np.zeros(len(q),bool)
    take[rings[4]]=True
    for _ in range(2):
        take[f[take[f].any(1)]]=True
    assert take[ref].all() and take.sum()==74
    p,left=_round_edges(p,f,left,rings,(1,2,3,4))
    source=np.vstack([f[sel],f[take[f].all(1)],left])
    ids=np.unique(source)
    mirror=np.full(len(p),-1,int)
    mirror[ids]=append(p[ids]*[-1,1,1])
    right=mirror[source[:,::-1]]
    # Restore the missing skin beneath the irregular right garter opening.
    a=start(rings[6],1900)
    new=append(np.array([[-157.0,34.7,801.6],[-151.3,-56.6,801.3]]))
    cap=[[1928,1914,1911],[2053,2055,2059]]
    for i,v in zip([12,19],new):
        u,b,c,d,e=a[i:i+5]
        cap.extend([[b,u,v],[c,b,v],[d,c,v],[e,d,v]])
    target=np.r_[a[:6],a[7:13],new[0],a[16:20],new[1],a[23:28],a[29:]]
    # Use the same soft tissue cross sections as the intact side. Taper the
    # strap marks gradually into the intact asymmetric upper thigh.
    lo=mirror[ref]
    mid=p[lo]
    last=p[target][::-1]
    last=np.roll(last,-np.argmin(np.linalg.norm(last-mid[0],axis=1)),axis=0)
    assert len(last)==len(mid)
    hi=append(.53*mid+.47*last)
    fill=np.vstack([left_strap,left,right,cap,_zip(p,lo,hi[::-1]),_zip(p,hi,target)])
    p,fill=_round_edges(p,f,fill,rings,(5,6))
    return p[len(q):],fill

