"""V50 | Fitted one-piece underbodice. Rebuild against this version's body chart.
Run with python -B Lining/make_lining.py. Lengths in mm until export.
The neck yoke remains the source 947. Its opening and its shoulder trim are
untouched. The skirt 946 joins at the upper edge only, clear of the waist hem.
"""
from pathlib import Path
import sys, json, hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
folder=Path(__file__).resolve().parent
root=folder.parent
sys.path.insert(0,str(root/'Physics'/'engine'))
import skin
body=dict(np.load(root/'Physics/Anatomy/body.npz'))
bp=body['pos'].astype(float)*1e3
F=body['faces']
a,b,c=bp[F].transpose(1,0,2)
normal=np.zeros_like(bp)
for f in F.T:np.add.at(normal,f,np.cross(b-a,c-a))
def unit(x):return x/np.maximum(1e-8,np.linalg.norm(x,axis=-1,keepdims=True))
normal=unit(normal)
def smooth(x):
    q=np.clip(x,0,1)
    return q*q*(3-2*q)
# Chart comes from the existing 64-point torso loops, with the two sleeve
# openings above the last complete upper loop. Only the intact arcs are used.
rings=np.r_[np.arange(256,1921,64),np.arange(1984,2135,50)]
heights=np.rint(bp[rings,2])
assert (heights==[942,954,966,978,990,1005,1020,1035,1050,1065,1080,1095,1110,1125,1140,1155,1170,1185,1200,1210,1220,1230,1240,1250,1260,1270,1280,1290,1300,1310,1320]).all()
def chart(r,j):
    j=j%64
    if r<=1920:return r+j
    assert j<=12 or 20<=j<=44 or j>=52,(r,j)
    return r+j-7*int(j>=20)-7*int(j>=52)
def surface(j,z):
    # Piecewise triangular support coordinates on the actual articulated body.
    l=np.clip(np.searchsorted(heights,z,side='right')-1,0,len(rings)-2)
    s=(z-heights[l])/(heights[l+1]-heights[l]);k=int(np.floor(j));t=j-k
    A=chart(rings[l],k); B=chart(rings[l],k+1)
    C=chart(rings[l+1],k); D=chart(rings[l+1],k+1)
    if s<t:q=np.array([A,B,D]);h=np.array([1-t,t-s,s])
    else:q=np.array([A,C,D]);h=np.array([1-s,s-t,t])
    return q,h,h@bp[q],unit(h@normal[q])
def weight(q,h):
    a=np.bincount(body['ids'][q].ravel().astype(int),weights=(body['weights'][q]*h[:,None]).ravel(),minlength=156)
    ids=np.argsort(-a)[:4];w=a[ids];return ids,w/w.sum()
source={k:skin.xyz[skin.sel(k)]*1000 for k in [946,947]}
# Ordered material edges, not a nearest-neighbour guess. 947/128 is the tip
# of a separate decorative flap above edge 123-127, deliberately left free.
front=dict(zip(range(-5,6),[143,141,140,135,132,131,127,123,120,119,115]))

rear=dict(zip(range(27,38),[48,44,42,39,37,36,26,20,16,13,11]))
yoke={j%64:i for j,i in {**front,**rear}.items()}
# Sculpt the armhole in its own material coordinates, below the clavicle.
arc=PchipInterpolator([0,1,2,3,4,5,6,7,8,9,10,12,14,16,17,19,21,23,24,25,26,27,28,29,30,31,32],
    [0,1.05,2.07,3.33,4.93,7.06,8.22,9.28,10.1,10.98,11.67,13.02,14.69,16.22,17.06,18.83,20.75,22.43,23.5,24.53,25.76,26.8,28,28.66,29.35,30.25,32])
drape=PchipInterpolator([0,1,2,3,4,5,6,7,8,9,11,13,15,17,19,21,23,24,25,26,27,32],
    [1277,1283,1292,1296,1297,1308,1303,1293,1281,1268,1250,1240,1234,1231,1234,1241,1254,1266,1284,1304,1319,1320])
positions=[];ii=[];ww=[];bi=[];bw=[];anchors=[]; coordinates=[]
Y=8; bridge=6
def vertex(j,z0,t=0):
    J=j if j<33 else j-64;k=abs(J);sg=1 if J>=0 else -1
    seam=-1
    if not t:
        z=z0;xj=j;v=0
    else:
        v=t/Y
        target=float(drape(k))
        if j in yoke:target=source[947][yoke[j],2]
        z=1200.+v*(target-1200)
        if k<=2:
            edge=np.interp(J,[-2,2],[source[946][2011,2],source[946][2009,2]])
            z=np.interp(t,[0,bridge,Y],[1200,edge,target])
        xj=J+sg*(arc(k)-k)*smooth(v)
        if t==Y and j in yoke:seam=skin.sel(947).start+yoke[j]
        if t==bridge and k==2:seam=skin.sel(946).start+(2009 if J>0 else 2011)
    q,h,p,n=surface(xj,z)
    ids,w=weight(q,h)
    # Tuck the hem inside the high-rise waistband. Maintain a
    # close 2.4–3.2 mm under the dress. The side seams have a shallow ridge.
    waist=1-smooth((z-967)/60)
    d=2.5+.35*np.cos((z-1050)/75)
    d+=.7*np.exp(-((k-16)/.84)**2)
    d+=.75*np.exp(-((k-5)/1.2)**2)*np.exp(-((z-1170)/85)**2)
    d=(1-waist)*d+waist*(1.09+.13*np.exp(-((z-950)/5)**2))
    d+=.55*np.exp(-((z-1065)/8)**2)
    d+=2.8*np.exp(-((z-1273)/49)**2)*(1-smooth((v-.72)/.28))
    d+=4.3*np.exp(-((k-6)/1.46)**2)*smooth((v-.52)/.38)
    d+=1.1*smooth((v-.70)/.30)
    P=p+n*d
    # Contour the underlap leading from the skirt's point into the chest
    # bib. Keep the chest cut-out and neckline completely outside this panel.
    if t and k<=5:
        a=smooth((z-1233)/30.)*(1-smooth((z-1262)/24.))
        P[1]-=6.3*a*np.exp(-(k/3.7)**4)
        P[0]-=2.2*a*np.exp(-(k/3.7)**4)
    if t and j in yoke:
        e=source[947][yoke[j]]
        a=smooth((v-.54)/.46)*(.38 if k<=2 else .78)
        P[:2]+=a*(e-P)[:2]
    if seam>=0:
        P=skin.xyz[seam]*1000
        ids,w=skin.ids[seam],skin.w[seam]
        h=h*0
    positions.append(P);ii.append(ids);ww.append(w);bi.append(q);bw.append(h);anchors.append(seam);coordinates.append([j,z])
    return len(positions)-1
rows=[[vertex(j,z)for j in range(64)]for z in heights[heights<=1200]]
r0=len(rows)-1
for t in range(1,Y+1):
    rows.append([vertex(j,0,t) if not(bridge<=t<Y and min(j,64-j)<2) else -1 for j in range(64)])
P=np.asarray(positions)
T=[];Q=[]
def tri(a,b,c):
    assert min(a,b,c)>=0
    T.append([a,b,c])
def quad(a,b,c,d):
    assert min(a,b,c,d)>=0
    Q.append([a,b,c,d])
for i,(lo,hi) in enumerate(zip(rows,rows[1:])):
    for j in range(64):
        k=(j+1)%64
        if i>=r0+bridge-1 and j in [62,63,0,1]:continue
        quad(lo[j],lo[k],hi[k],hi[j])
# Stitch the long upper edge of the existing skirt with a true single edge.
lo=rows[r0+bridge-1];mid=rows[r0+bridge];a,b=mid[-2],mid[2]
tri(lo[-2],lo[-1],a);tri(lo[-1],lo[0],a);tri(lo[0],b,a)
tri(lo[0],lo[1],b);tri(lo[1],lo[2],b)
hi=rows[-1];l,r=rows[-2][-2],rows[-2][2]
tri(a,b,hi[0]);tri(a,hi[0],hi[-1]);tri(b,hi[1],hi[0])
tri(a,hi[-1],l);tri(b,r,hi[1]);tri(l,hi[-1],hi[-2]);tri(r,hi[2],hi[1])
faces=T.copy()
for a,b,c,d in Q:
    faces.extend([[a,b,c],[a,c,d]])
out=dict(pos=(P*.001).astype('f'),faces=np.array(faces,'i'),ids=np.array(ii,'i'),weights=np.array(ww,'f'),
    anchors=np.array(anchors,'i'),body_index=np.array(bi,'i'),body_weight=np.array(bw,'f'),
    quad=np.array(Q,'i'),tri=np.array(T,'i'),chart=np.asarray(coordinates,'f'))
# Transfer a local tail of the inherited chest rotation before skinning.
# Blend only bind-space shape-key deltas, never collision displacements.
from scipy.spatial import cKDTree
u=np.flatnonzero(out['anchors']>=0)
dist,near=cKDTree(P[u]).query(P,3)
g=1/np.maximum(dist,1)**2
g=g/g.sum(1,keepdims=True)
g*=smooth(1-dist[:,0,None]/51.)
g[u]=0
out['fade_index']=out['anchors'][u[near]]
out['fade_weight']=g.astype('f')
np.savez_compressed(folder/'lining.npz',**out)
print(len(P),len(Q),len(T),len(faces),np.sum(out['anchors']>=0))

