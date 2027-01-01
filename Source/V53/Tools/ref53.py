"""V53. Evaluate F171 neck + shoulder against PMX sources and test actual skin/cloth boundaries.
Python >=3.10, NumPy + SciPy. Run from any cwd. Optional args are new trial tags with
Temp/{trial}.npz and Temp/natural{trial}.npz. --raw confirms the actual PMX binaries
in the original local downloads against the intermediate V52.9 extracted geometry.
"""
from pathlib import Path
import sys,os,json
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.spatial import cKDTree

R=Path(__file__).resolve().parents[1]
OLD=R.parent/'V52.16'
REF=R.parent/'V52.9'
def rnd(x):return float(round(float(x),3))
def val(v):return [rnd(x) for x in v]
def cross(t,i,a):
    x=t[:,:,i]
    t=t[(x.min(1)<=a)&(x.max(1)>a)]
    s=t.reshape(-1,3)
    e=np.roll(t,1,axis=1).reshape(-1,3)
    j=(s[:,i]>a)!=(e[:,i]>a)
    return s[j]+(e[j]-s[j])*((a-s[j,i])/(e[j,i]-s[j,i]))[:,None]
def coat_parts(p,f,l,places=2):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    m=(l==10)
    if places is not None:
        x,ix=np.unique(p[m].round(places),axis=0,return_inverse=True)
    else:
        x=p[m];ix=np.arange(len(x))
    index=np.full(len(p),-1);index[m]=ix.reshape(-1)
    a=index[f[m[f[:,0]]]]
    pairs=np.sort(np.stack([a,a[:,[1,2,0]]],axis=2).reshape(-1,2),axis=1)
    edges,ids=np.unique(pairs,axis=0,return_inverse=True)
    # Only full edge contact, omitting endpoints or any skin attachment.
    b=ids.reshape(-1,3)
    _,labels=connected_components(coo_matrix((np.ones(b.size),(b.ravel(),b[:,[1,2,0]].ravel())),shape=(len(edges),len(edges))),directed=False)
    out=[]
    for tag in np.argsort(-np.bincount(labels[b[:,0]])):
        sub=a[labels[b[:,0]]==tag]
        pts=x[np.unique(sub)]
        if len(pts)<100:continue
        if pts[:,2].max()<1150 or pts[:,2].min()>1350:continue
        out.append(dict(nfaces=len(sub),npoints=len(pts),lo=val(pts.min(0)),hi=val(pts.max(0))))
    return out
def raw_check(k,raw=False):
    d=dict(np.load(REF/'Temp/ref'/(k+'.npz')))
    sha=str(d['sha'])
    assert sha==json.loads((OLD/'Audit/refs10.json').read_text('utf-8'))['models'][k]['sha']
    p,f,l=d['p'],d['f'].astype('i'),d['part']
    if raw:
        sys.path.insert(0,str(REF/'Tools/ref529'))
        from pm import pm
        src=pm(k)
        assert src['sha']==sha and np.array_equal(src['p'],p) and np.array_equal(src['f'],f)
        for slot,(_,_,start,end,_,_) in enumerate(src['mats']):
            assert np.all(l[f[start:end]]==slot)
    skin=l==9; cloth=np.isin(l,[10,11,12,13])
    def edges(sel):
        a=f[sel[f[:,0]]]
        z=np.concatenate([a[:,[0,1]],a[:,[0,2]],a[:,[1,2]]])
        return np.unique(np.sort(z,axis=1),axis=0)
    s=edges(skin)
    c=edges(cloth)
    def endpoints(edges):
        return p[edges].reshape(-1,6)
    # A skin edge may be paired to a garment edge in either winding.
    ds,js=cKDTree(endpoints(np.vstack((c,c[:,::-1])))).query(endpoints(s))
    se=s[ds<.001]
    ce=np.vstack([c,c[:,::-1]])[js[ds<.001]]
    # Remove duplicate UV/chart edge positions, rounding to 0.01 mm.
    pos,idx=np.unique(p.round(2),axis=0,return_inverse=True)
    uu=np.unique(np.sort(idx.reshape(-1)[se],axis=1),axis=0)
    pose=np.load(OLD/'Temp'/('refs'+k+'.npz'))['v']
    errors=np.linalg.norm(pose[:,se]-pose[:,ce],axis=-1).max(axis=(0,2))
    weights={}
    for side in ('左','右'):
        b=d['n'].tolist().index(side+'腕')
        weights[side]=int(np.sum(np.any((d['ids'][skin]==b)&(d['ws'][skin]>.01),axis=1)))
    zs=p[f[skin[f[:,0]]],2]
    empty=None
    if not np.any((zs.min(1)<1330)&(zs.max(1)>1330)):
        empty=[rnd(zs[zs<1330].max()),rnd(zs[zs>1330].min())]
    return dict(sha256=sha,PMX_binary_matched=raw,cloth1_edge_components_round4=coat_parts(p,f,l,4),skin_vertices=int(skin.sum()),arm_skin_weights_gt_1pct=weights,rest_skin_free_band_containing_z1330=empty,
                shared_vertex_indices=len(np.intersect1d(s,c)),coincident_edges_raw=len(se),coincident_edges_unique=len(uu),
                coincident_skin_edges_within_point1_mm_over_11_samples=int(np.sum(errors<.1)),max_edge_endpoint_gap_mm=rnd(errors.max()) if len(se) else None)
def neck_width(t,z):
    a=cross(t,2,z).reshape(-1,2,3)
    a=a[(np.abs(a[:,:,0])<=64).all(1)&(np.abs(a[:,:,1])<72).all(1)]
    if not len(a):return None
    p=a.reshape(-1,3)
    # Whole circumference test. PMX seam duplications produce sub-um residuals.
    h=cKDTree(p).query_ball_point(p,r=.005,return_length=True)
    return dict(span=rnd(np.ptp(p[:,0])),closed=bool((h>=2).all()))
def front(v,f,lab,chin):
    # Sample an orthographic strip at 0.25 mm spacing. Z raster, front = -Y.
    X=np.arange(-40,40,.25)+.125; Z=np.arange(1370,1460,.25)+.125
    tr=v[f]
    alive=(tr[:,:,0].min(1)<40)&(tr[:,:,0].max(1)>-40)&(tr[:,:,2].min(1)<1460)&(tr[:,:,2].max(1)>1370)
    tris=tr[alive];parts=lab[f[alive,0]]
    Y=np.full((len(Z),len(X)),1e6);H=np.full(Y.shape,0,dtype=int)
    for ((x0,y0,z0),(x1,y1,z1),(x2,y2,z2)),part in zip(tris,parts):
        det=(x1-x0)*(z2-z0)-(x2-x0)*(z1-z0)
        if abs(det)<1e-10:continue
        x=slice(*X.searchsorted([min(x0,x1,x2),max(x0,x1,x2)]))
        z=slice(*Z.searchsorted([min(z0,z1,z2),max(z0,z1,z2)]))
        if x.stop<=x.start or z.stop<=z.start:continue
        dx=X[None,x]-x0;dz=Z[z,None]-z0
        a=(dx*(z2-z0)-dz*(x2-x0))/det
        b=(dz*(x1-x0)-dx*(z1-z0))/det
        yy=y0+a*(y1-y0)+b*(y2-y0)
        good=(a>=-1e-8)&(b>=-1e-8)&(a+b<=1+1e-8)&(yy<Y[z,x])
        Y[z,x][good]=yy[good];H[z,x][good]=part
    # 40 mm central window directly below chin. Excludes back collar hidden by neck.
    i=np.abs(X)<20
    j=(Z<chin)&(Z>chin-48)
    skin=(H[j][:,i]==1)
    z=Z[j]
    cols=H[j][:,i]==2
    tops=np.max(np.where(cols,z[:,None],-np.inf),axis=0)
    tops=tops[tops>0]
    return dict(front_visible_skin_mm2=rnd(skin.sum()/16),mean_exposed_height_mm=rnd(skin.mean()*48),
                front_collar_top_Z_median=rnd(np.median(tops)) if len(tops) else None,
                chin_to_front_collar=rnd(chin-np.median(tops)) if len(tops) else None)
def measure(k,folder=None):
    ref=k in ('D','X')
    if folder is None:folder=(OLD if k in ['D','X','C3'] else R)/'Temp'
    d=dict(np.load(folder/(('refs'if ref else '')+k+'.npz')))
    nat=d if ref else dict(np.load(folder/('natural'+k+'.npz')))
    idx=list(d['frames']).index(1) if ref else 0
    v=nat['v'][idx].astype('d');f=nat.get('f',d['f']);lab=d['part'] if ref else d['ids'][d['part']]
    sh=nat['joints'][idx,nat['names'].tolist().index('shoulderL')]
    if not ref and 'hidden' in d:f=f[~d['hidden'][d['part'][f[:,0]]].astype(bool)]
    skin=lab==(9 if ref else '0972');face=lab==(0 if ref else '0010');cloth=np.isin(lab,[10,11,12,13] if ref else ['Dress','0937','0940'])
    t=v[f[skin[f[:,0]]]]
    chin=v[face,2].min()
    def top(x,tt):
        a=cross(tt,0,x)
        a=a[(abs(a[:,1])<80)&(a[:,2]<1440)&(a[:,2]>1300)]
        return rnd(a[:,2].max()) if len(a) else None
    zh={x:top(x,t) for x in range(50,151,5)}
    tt=v[f[cloth[f[:,0]]]]
    cc={x:top(x,tt) for x in range(50,151,5)}
    at=top(sh[0],t)
    l=np.zeros(len(v),'i')
    l[skin]=1;l[cloth]=2
    return dict(chin=rnd(chin),left_shoulder_joint=val(sh),skin_top_Z_by_X=zh,cloth_top_Z_by_X=cc,
                shoulder_top_at_joint_x=at,chin_to_shoulder=rnd(chin-at) if at else None,
                chin_to_x90=rnd(chin-zh[90]) if zh[90] else None,
                neck_by_Z={z:neck_width(t,z) for z in range(1410,1441,5)},
                front=front(v,f,l,chin))
if __name__=='__main__':
    args=sys.argv[1:];raw='--raw' in args
    poses={k:measure(k) for k in ['C3','D','X']+[k for k in args if not k.startswith('--')]}
    results=dict(units='mm. Trial F171 vs aligned reference F001, +X character left. C3 is the V52.16 baseline. PMX skin slot 9 and cloth slots 10-13. Neck is measured at |X| <=64 mm, |Y| <72 mm. The D skin cutoff gives open/missing slices. Shoulder heights are maxima at each X under Z1440, over Z1300 and |Y|<80. Front estimates use 0.25 mm orthographic samples in central 40 mm x 48 mm window below chin on the solid triangles, no texture transparency. Endpoints of coincident skin and garment edges have summed squared offsets below 0.001^2 mm² in rest pose. Unique edge count merges duplicate charts after rounding to 0.01 mm. Cloth1 components are connected by paired same-position edges after rounding to 0.0001 mm. Only report components of at least 100 vertices overlapping Z1150–1350 mm.',models=poses,raw={k:raw_check(k,raw) for k in ['D','X']})
    assert all(np.isfinite([q['chin'] for q in poses.values()]))
    for k,q in poses.items():print(k,q['chin_to_x90'],q['chin_to_shoulder'],q['neck_by_Z'][1425],q['front'])
    print(results['raw'])
    outfile=R/'Audit/ref53.json'
    outfile.write_text(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
