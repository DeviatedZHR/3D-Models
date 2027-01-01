"""Optional X1 forefoot continuation in millimetres, after legs.patch.
A single webbed transverse row splits into five rounded distal rings.
The S1 ankle, arch, plantar support and original skin anchors stay locked.
"""
import numpy as np
from legs import _zip
from shell import loops

# Anchors relative to the first S1 foot point appended by legs.patch().
_SEAM=np.array([5177,5213,5251,5330,5370,5410,5420,5421,5422,5382,5383,5344,
                5304,5264,5225,5224,5187,5186,5185,5184,5183,5182,5181,5180,5179,5178])-4777
def _cut(p,t,r):
    m=(p[t,2]<90).all(1)&(p[t,1]<-55).all(1)&(p[t,0]>0).all(1)
    d={(a,b):j for j in np.flatnonzero(m) for a,b in zip(t[j],t[j,[1,2,0]])}
    fence=set(zip(r,np.roll(r,-1)))
    todo=[d[a,b] for a,b in fence]
    gone=set()
    while todo:
        k=todo.pop()
        if k in gone:continue
        gone.add(k)
        for a,b in zip(t[k],t[k,[1,2,0]]):
            if (a,b) not in fence:todo.append(d[b,a])
    sel=np.array(sorted(gone),int)
    assert set(loops(t[sel])[0])==set(r)
    return sel

def _build(p,r):
    w=list(p);f=[]
    def add(a):
        i=len(w);w.append(np.asarray(a,float));return i
    band=np.array([
        [42.95,-114,36.0],[43.75,-114,33.1],[45.5,-114,30.5],[48.4,-114,29.1],[52.8,-114,28.5],
        [58.,-114,27.9],[63,-114,27.55],[69,-114,27.4],[75,-114,27.5],[81,-114,27.85],
        [86.7,-114,28.45],[91.7,-112,29.3],[96.3,-110,30.7],[98,-108,33.0],[99.3,-106,36.1],
        [99.9,-102,39.8],[99.6,-99.5,43.0],[98.2,-98.7,46.3],[95.4,-100.6,48.8],
        [92.4,-105,50.45],[89,-111,51.15],[85,-115.4,51.55],[81,-119,51.77],
        [76,-121.7,51.96],[71,-123.0,52.05],[66,-123.1,52.11],[61,-122.5,52.1],
        [56.5,-120.3,51.8],[52.3,-117,50.95],[49,-114.6,49.2],[46.7,-113.7,46.9],
        [44.65,-113.4,43.8],[43.6,-113.9,39.7]])
    rr=np.array([add(v) for v in band])
    f.extend(_zip(np.array(w),r[::-1],rr))
    x=np.array([44.8,60.3,71.85,81.65,90.1,97.25])
    y=np.array([-129.3,-135.65,-134.6,-131.1,-125.05,-117.1])
    top=np.array([46.5,46.7,46.,45.45,43.9,41.75])
    bot=np.array([31.,29.5,29.0,29.1,29.7,31.1])
    # Ring orientation: +X, +Z, -X, -Z viewed from the distal end.
    shared={}
    def root(i,k):
        side=1 if k in [14,15,0,1,2] else 0 if 6<=k<=10 else -1
        edge=i+side
        if side!=-1 and 0<edge<5:
            zz=(k+2)%16 if side else 10-k
            if (edge,zz) not in shared:
                shared[edge,zz]=add([x[edge],y[edge],bot[edge]+zz*.25*(top[edge]-bot[edge])])
            return shared[edge,zz]
        a=k*np.pi/8
        if k in [3,4,5,11,12,13]:
            b=(6-k)*.25 if k<=5 else (k-10)*.25
            frac=1.5*np.sin(np.pi*b)
            axis=top if k<6 else bot
            z=axis[i]*(1-b)+axis[i+1]*b+(frac if k<6 else -.52*frac)
        else:
            b=.5+.5*np.cos(a)
            z=(bot[edge]+top[edge])*.5+(top[edge]-bot[edge])*.5*np.sin(a)
        return add([x[i]*(1-b)+x[i+1]*b,y[i]*(1-b)+y[i+1]*b,z])
    roots=[np.array([root(i,k) for k in range(16)]) for i in range(5)]
    # Remove the paired internal web edges to obtain the single proximal ring.
    d={(a,b) for h in roots for a,b in zip(h,np.roll(h,-1))}
    ed={a:b for a,b in d if (b,a) not in d}
    a=next(iter(ed));outer=[]
    while a in ed:outer.append(a);a=ed.pop(a)
    assert not ed and len(outer)==48
    f.extend(_zip(np.asarray(w),rr[::-1],np.array(outer)))
    # End plane, tip axis, half widths, thickness and vertical centreline.
    profiles=[
        (-155.9,54.75,7.35,8.56,37.9),
        (-156.28,66.85,5.12,7.55,37.75),
        (-151.8,76.8,4.54,6.95,37.05),
        (-144.55,85.2,3.84,6.45,36.55),
        (-134.4,92.55,3.4,5.22,36.2)]
    starts=[]
    for i,(end,cx,rx,rz,cz) in enumerate(profiles):
        row=roots[i];p0=np.array(w)[row]
        sy=(y[i]+y[i+1])*.5
        sx=(x[i]+x[i+1])*.5
        starts.append(len(w))
        for u,width,height,lift in [
                (.042,.925,1.,.10),(.16,.96,1.,.13),(.36,.936,.90,.19),(.53,.915,.82,-.03),
                (.69,.952,.856,-.15),(.8,.935,.823,-.11),(.9,.79,.675,-.04),
                (.976,.446,.387,0.)]:
            a=np.arange(16)*np.pi/8
            vx=np.sign(np.cos(a))*np.abs(np.cos(a))**.87
            vz=np.sign(np.sin(a))*np.abs(np.sin(a))**.78
            x1=sx+(cx-sx)*u
            z1=cz+lift
            section=np.stack((x1+rx*width*vx,
                              (1-u)*sy+u*end+(p0[:,1]-sy)*(1-u)**1.80,
                              z1+rz*height*vz),1)
            if u<.06:
                # A shallow U-turn at each shared web avoids a zero-width cusp.
                section=.29*section+.71*p0
                section[:,1]=p0[:,1]-.58
                if i<4:
                    section[[14,15,0,1,2],0]=x[i+1]-np.array([.64,.7,.73,.7,.64])
                if i>0:
                    section[6:11,0]=x[i]+np.array([.64,.7,.73,.7,.64])
            nxt=np.array([add(a) for a in section])
            for j in range(16):
                a,b=row[j-1],row[j];c,d=nxt[j],nxt[j-1]
                if np.linalg.norm(w[a]-w[c])<np.linalg.norm(w[b]-w[d]):f.extend([[a,b,c],[a,c,d]])
                else:f.extend([[a,b,d],[b,c,d]])
            row=nxt
        cap=add([cx,end,cz])
        for k in range(16):f.append([row[k-1],row[k],cap])
    pts=np.array(w)
    t=np.array(f,int)
    # Gentle dorsal transitions, limited to new rings; retain each terminal.
    a,b=t.ravel(),np.roll(t,1,axis=1).ravel()
    m=a>=len(p);a=a[m]-len(p);b=b[m]
    mix=np.full(len(pts)-len(p),.25);mix[starts[0]-len(p):]=.13
    for i in shared.values():mix[i-len(p)]=.095
    for i in starts:mix[i+128-len(p)]=0.
    for _ in range(2):
        avg=np.zeros_like(pts[len(p):])
        np.add.at(avg,a,pts[b])
        pts[len(p):]+=mix[:,None]*(avg/np.bincount(a)[:,None]-pts[len(p):])
    return pts[len(p):],t

def patch(q,G,v,t):
    p=np.vstack((q,v));r=_SEAM+len(q)
    remove=_cut(p,t,r)
    add,f=_build(p,r)
    # The other foot is the exact mirror of the reconstructed S1 last.
    lut={tuple(z):i for i,z in enumerate(p) if z[2]<90}
    mir=np.full(len(p)+len(add),-1,int)
    for i in np.unique(t[remove]):mir[i]=lut[tuple(p[i]*[-1,1,1])]
    key={tuple(sorted(h)):i for i,h in enumerate(t)}
    opposite=np.array([key[tuple(sorted(h))] for h in mir[t[remove]]])
    mir[len(p):]=np.arange(len(add))+len(p)+len(add)
    assert np.all(mir[f]>=0)
    keep=np.ones(len(t),bool);keep[remove]=False;keep[opposite]=False
    allv=np.vstack((q,v,add,add*[-1,1,1]))
    allt=np.vstack((t[keep],f,mir[f[:,::-1]]))
    live=np.ones(len(allv),bool);live[len(q):]=False;live[allt]=True
    return allv[live][len(q):],(np.cumsum(live)-1)[allt]

