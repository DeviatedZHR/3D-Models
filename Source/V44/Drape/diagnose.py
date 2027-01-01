"""Mesh-space diagnostic passes. IDs follow V43 game mesh data, independent from the browser's normal shader."""
from diag import *
fixed=dict(np.load('final.npz'))
from collections import defaultdict
from scipy.spatial import cKDTree
def measure(X,n=946):
    t=I[n]; p=P[n]
    sel=(abs(p[t].mean(1)[:,0])<.128)&(p[t].mean(1)[:,1]<-.08)&(p[t].mean(1)[:,2]<1.)
    tris=t[sel]
    def edges(x):
        a,b,c=x[tris].transpose(1,0,2)
        return np.cross(b-a,c-a), np.stack([length(a-b),length(c-a),length(c-b)],1)
    pairs=defaultdict(list)
    for k,r in enumerate(tris):
        for a,b in zip(r,np.roll(r,1)):
            pairs[min(a,b),max(a,b)].append(k)
    a,b=np.array([v for v in pairs.values() if len(v)==2]).T
    N0,E0=edges(p);N1,E1=edges(X)
    rel=length(N1)/np.maximum(1e-11,length(N0))
    def angle(q):
        n=q/length(q)[:,None].clip(1e-11)
        return np.degrees(np.arccos(((n[a]*n[b]).sum(1)).clip(-1,1)))
    m=angle(N0)<15
    phi=angle(N1)[m]
    return dict(triangles=len(tris),originalSmoothPairs=int(m.sum()),areaUnder10pct=int(sum(rel<.1)),maxEdgeMM=round(float(E1.max()*1000),2),edgeStretchP95=round(float(np.percentile(E1/E0.clip(.001),95)),2),hingeOver60=int(sum(phi>60)),angle95=round(float(np.percentile(phi,95)),2),angleMean=round(float(phi.mean()),2))
def plate(f):
    rows=[]
    for label,v in [('Fit off','nofit'),('V43 original',{}),('V44 corrected',fixed)]:
        images=[]
        for title,mode,meshes in [('Surface',0,[849,944,946,940,848,844]),('Back + mesh',1,[946]),('Normals',2,[946]),('Depth',3,[946]),('Skin groups',4,[946])]:
            out=shot(f,v,.48,.34,416,mode,meshes,.653)
            out=out[48:348,35:402]
            bg=np.full((349,371,3),[21,28,41],'uint8')
            bg[44:344,2:369]=out
            cv2.putText(bg,label+'    /    '+title,(12,27),cv2.FONT_HERSHEY_SIMPLEX,.51,(224,223,226),1,cv2.LINE_AA)
            images.append(bg)
        rows.append(images)
    write(base/f'front-{f}.png',rows)
quality={}
for f in range(1057,1066):
    x=A[946][F[f]]
    a={'V43':measure(x),'V44':measure(x+fixed['Game_0946'][F[f]])}
    if f'{f}-946' in N:a['Fit off']=measure(N[f'{f}-946'])
    quality[f]=a
for f in [1058,1065]:plate(f)
Path('fold.json').write_text(json.dumps(quality,indent=2))
print(quality[1065])
