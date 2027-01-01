"""X1 / V53.5 shorts. Re-cut only the folds returning to the game skin.
Run with python -B Tools/shorts535.py from V53.5. All positions are in mm.
"""
from pathlib import Path
import numpy as np
import sys,json,hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'V52.9'/'Tools'/'ref529'))
sys.path.append(str(ROOT.parent/'V53.4'/'Tools'))
import pm,shell
import open3d as o
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def components(pts,t):
 u=np.unique(t)
 _,k,inv=np.unique(pts[u].round(3),axis=0,return_index=True,return_inverse=True)
 lut=np.full(len(pts),-1,int);lut[u]=inv.ravel()
 f=lut[t]
 g=coo_matrix((np.ones(f.size),(f.ravel(),np.roll(f,-1,axis=1).ravel())),shape=(len(k),len(k)))
 n,label=connected_components(g,directed=False)
 sizes=np.bincount(label)
 for i in np.argsort(-sizes):
  sel=label[f[:,0]]==i; yield u[k][f[sel]],np.flatnonzero(sel)

def mesh(p,t):
    return o.geometry.TriangleMesh(o.utility.Vector3dVector(p),o.utility.Vector3iVector(t))

def source():
    src=pm.pm('X')
    with np.load(ROOT.parent/'V52.9/Temp/ref/X.npz') as old:
        assert str(old['sha'])==str(src['sha'])
    name,tex,start,end,*_=src['mats'][10]
    assert name=='Cloth1'
    tri=src['f'][start:end][:,[0,2,1]]
    with np.load(ROOT.parent/'V53.3/Temp/refsX.npz') as x:
        p=x['v'][0].astype(float)
    faces,idx=next((b,I) for b,I in components(p,tri) if len(b)==1187 and p[b,2].min()>850 and p[b,2].max()<1040)
    ids,inv=np.unique(faces,return_inverse=True)
    assert len(ids)==638
    assert np.max(abs(src['p'][ids]-p[ids]))<.001
    v=p[ids];f=inv.reshape(faces.shape)
    rims=shell.loops(f)
    assert sorted(map(len,rims))==[24,24,43]
    # These three original rings return under the outer piece and terminate
    # directly on deleted game skin. Retain the outside and replace the returns.
    use=~np.isin(f,np.concatenate(rims)).any(1)
    d,k=np.unique(f[use],return_inverse=True)
    origin=dict(character=str(src['title']),pmx_sha256=src['sha'],material=name,texture_reference=tex,
                material_triangles_halfopen=[start,end],source_faces=len(f),source_welded_points=len(v),
                source_z=[float(v[:,2].min()),float(v[:,2].max())],return_faces_removed=int((~use).sum()),
                retained_triangles=int(use.sum()),retained_welded_points=len(d),
                topology='Connected Cloth1 shorts panel, matched via PMX hash and all welded F000 point positions. Trim the three skin-return rims. No belt or hardware.')
    return v[d],k.reshape(-1,3),ids[d],idx[use]+start,origin

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-9)

class Skin:
    def __init__(self,p,t):
        self.p=p;self.t=t
        self.mesh=mesh(p,t);self.mesh.compute_vertex_normals()
        self.normals=np.asarray(self.mesh.vertex_normals)
        self.scene=o.t.geometry.RaycastingScene(nthreads=2)
        self.scene.add_triangles(o.t.geometry.TriangleMesh.from_legacy(self.mesh))
    def nearest(self,p):
        a=self.scene.compute_closest_points(np.ascontiguousarray(p,dtype='f'),nthreads=2)
        near=a['points'].numpy();ix=a['primitive_ids'].numpy()
        uv=a['primitive_uvs'].numpy();w=np.c_[1-uv.sum(1),uv]
        n=unit((self.normals[self.t[ix]]*w[:,:,None]).sum(1))
        delta=p-near
        sd=np.linalg.norm(delta,axis=1)*np.sign((delta*n).sum(1))
        return sd,n

def edgegraph(f,n):
    a=np.unique(np.sort(np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()],1),axis=0)
    i,j=a.T
    g=coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n))
    g=(g+g.T).tocsr()
    return g.multiply(1./np.asarray(g.sum(1))).tocsr()

def split(v,f):
    edge,ix=np.unique(np.sort(np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel())),1),axis=0,return_inverse=True)
    a,b,c=f.T;u,w,k=ix.reshape(-1,3).T+len(v)
    return np.vstack((v,v[edge].mean(1))),np.stack([np.c_[a,u,k],np.c_[u,b,w],np.c_[k,w,c],np.c_[u,w,k]],1).reshape(-1,3)

def curves(v):
    x,y,z=v.T
    return 1023.8+.13*y,840.+.085*(abs(x)-80.)+.015*y

def relax(v,f,skin,iterations,weight):
    graph=edgegraph(f,len(v))
    rims=sorted(shell.loops(f),key=lambda r:v[r,2].mean())
    leg=np.r_[rims[0],rims[1]];waist=rims[2]
    b=np.r_[leg,waist]
    for j in range(iterations):
        delta=graph@v-v
        for h in rims:delta[h]=.5*(v[np.roll(h,-1)]+v[np.roll(h,1)])-v[h]
        v+=weight*delta
        x,y,z=v.T
        w,h=curves(v)
        # Approach the actual body while keeping cloth bridging broad concavities.
        dist,n=skin.nearest(v)
        adjust=np.maximum(.43*(3.6-dist),-1.08)
        adjust*=np.where(dist>10,np.exp(-((dist-10)/5)**2),1.)
        adjust=np.maximum(adjust,2.6-dist)
        # Medial fabric is under transverse tension. Let it bridge the central
        # gap rather than project onto one of the nearer thighs.
        across=np.exp(-(x/46.)**4)*np.clip((948.-z)/45.,0.,1.)
        adjust=np.maximum(adjust,0.)+np.minimum(adjust,0.)*(1-across)
        v+=adjust[:,None]*n
        v[leg,2]=h[leg];v[waist,2]=w[waist]
    return v

def closest_push(v,f,skin,goal=2.25):
    # Bidirectional point/triangle queries also catch a body crest between
    # garment samples. Keep the collars locked in height during correction.
    d,n=skin.nearest(v)
    push=np.maximum(0.,goal-d)
    scene=o.t.geometry.RaycastingScene(nthreads=2)
    scene.add_triangles(o.t.geometry.TriangleMesh.from_legacy(mesh(v,f)))
    p=skin.p
    ret=scene.compute_closest_points(p.astype('f'),nthreads=2)
    ids=ret['primitive_ids'].numpy()
    delta=ret['points'].numpy()-p
    dist=np.linalg.norm(delta,axis=1)
    near=dist<goal
    signed=dist*np.sign((delta*skin.normals).sum(1))
    np.maximum.at(push,f[ids[near]].ravel(),np.repeat(goal-signed[near],3))
    edges=shell.edges(f)[2];de=skin.nearest(v[edges].mean(1))[0]
    np.maximum.at(push,edges.ravel(),np.repeat(goal-de,2))
    dc=skin.nearest(v[f].mean(1))[0]
    np.maximum.at(push,f.ravel(),np.repeat(goal-dc,3))
    return push,n,float(d.min()),float(dist.min())

def offset(v,f,skin):
    g=edgegraph(f,len(v))
    for _ in range(6):
        inc,n,_,_=closest_push(v,f,skin)
        if inc.max()<.002:break
        for _ in range(4): inc=np.maximum(inc,.90*(g@inc))
        v+=inc[:,None]*n*1.06
    return v

def fit(v,f,skin):
    rims=sorted(shell.loops(f),key=lambda r:v[r,2].mean())
    from scipy.sparse.csgraph import dijkstra
    g=edgegraph(f,len(v))
    leg=dijkstra(g,indices=np.r_[rims[0],rims[1]],min_only=True,unweighted=True)
    waist=dijkstra(g,indices=rims[2],min_only=True,unweighted=True)
    w,h=curves(v)
    v[:,2]+=np.maximum(0.,1-waist*.37)*(w-waist*9.-v[:,2])
    v[:,2]+=np.maximum(0.,1-leg*.45)*(h+leg*15.-v[:,2])
    v=relax(v,f,skin,16,.34)
    v,f=split(v,f)
    v=relax(v,f,skin,18,.33)
    return offset(v,f,skin),f

def exact_clearance(v,f,skin):
    # The minimum distance of disjoint triangular surfaces is attained at a
    # vertex/face pair or at two edges. The existing intersection check remains
    # independent. Parallel edges need no separate case (end point suffices).
    from scipy.spatial import cKDTree
    _,_,forward,back=closest_push(v,f,skin)
    bound=min(forward,back)
    a,b=v[shell.edges(f)[2]].transpose(1,0,2)
    c,d=skin.p[shell.edges(skin.t)[2]].transpose(1,0,2)
    keep=((np.minimum(c,d)<v.max(0)+bound)&(np.maximum(c,d)>v.min(0)-bound)).all(1)
    c,d=c[keep],d[keep]
    u=b-a;w=d-c
    radius=bound+.5*(np.linalg.norm(u,axis=1).max()+np.linalg.norm(w,axis=1).max())
    tree=cKDTree((a+b)/2)
    hits=tree.sparse_distance_matrix(cKDTree((c+d)/2),radius,output_type='coo_matrix')
    i,j=hits.row,hits.col
    ok=((np.maximum(a,b)[i]+bound>np.minimum(c,d)[j])&(np.minimum(a,b)[i]-bound<np.maximum(c,d)[j])).all(1)
    i,j=i[ok],j[ok]
    u,w=u[i],w[j];r=a[i]-c[j]
    dot=lambda a,b:np.sum(a*b,axis=1)
    h=dot(u,u);k=dot(w,w);b=dot(u,w);a=dot(u,r);c=dot(w,r)
    det=h*k-b*b
    i=(b*c-a*k)/np.maximum(det,1e-14);j=(h*c-a*b)/np.maximum(det,1e-14)
    use=(det>1e-14)&(i>=0)&(i<=1)&(j>=0)&(j<=1)
    dist=np.linalg.norm(r[use]+u[use]*i[use,None]-w[use]*j[use,None],axis=1)
    return dict(vertex_face=forward,body_vertex_garment_face=back,minimum=float(min(bound,dist.min(initial=np.inf))))

def check(v,f,skin):
    m=mesh(v,f)
    c=mesh(np.vstack((skin.p,v)),np.vstack((skin.t,f+len(skin.p))))
    inter=np.asarray(c.get_self_intersecting_triangles()).reshape(-1,2)
    selfpairs=inter[(inter>=len(skin.t)).all(1)]-len(skin.t)
    pairs=inter[(inter>=len(skin.t)).sum(1)==1]
    print("self",len(selfpairs),"skin",len(pairs),flush=True)
    for arr in (selfpairs,pairs):
        if len(arr):
            ids=arr[:,1]-len(skin.t) if arr is pairs else arr[:,1]
            print(np.round(v[f[ids]].mean(1)[:8],1))
    e,multi,all_edges=shell.edges(f)
    stats={}
    for key,data in [('vertex',v),('mid_edge',v[all_edges].mean(1)),('centroid',v[f].mean(1))]:
        q=skin.nearest(data)[0]
        print(key,len(q),np.round(np.percentile(q,[0,5,50,95,100]),2),'low',data[q.argmin()].round(1))
        stats[key]=np.percentile(q,[0,5,50,95,100]).tolist()
    rings=[]
    for r in shell.loops(f):
        h=v[r];bounds=h[:,2]
        rings.append(dict(rim='waist' if bounds.mean()>960 else ('leg_X+' if h[:,0].mean()>0 else 'leg_X-'),
                          points=len(h),zmin=float(bounds.min()),zmax=float(bounds.max()),length_mm=float(np.linalg.norm(h-np.roll(h,-1,axis=0),axis=1).sum())))
    clear=exact_clearance(v,f,skin)
    print('rings',rings,'clearance',clear)
    return dict(vertices=len(v),faces=len(f),self_pairs=len(selfpairs),body_pairs=len(pairs),rims=rings,
                manifold_edges=bool(m.is_edge_manifold(True)),manifold_vertices=bool(m.is_vertex_manifold()),
                clearance_mm=clear,orientable=bool(m.is_orientable()),signed_gaps_mm_min_p05_median_p95_max=stats)
def main():
    body=ROOT/'Temp/body.npy'
    with np.load(ROOT.parent/'V53.4/Temp/result.npz') as a:
        p=np.load(body) if body.exists() else a['p'];t=a['f']
    v,f,ref,source_f,origin=source()
    skin=Skin(p,t)
    v,f=fit(v.copy(),f,skin)
    audit=check(v,f,skin)
    print(v.min(0),v.max(0))
    assert audit['self_pairs']==audit['body_pairs']==0
    path=ROOT/'Temp/shorts.npz'
    np.savez(path,p=v,f=f,source_vertex=np.r_[ref,np.full(len(v)-len(ref),-1)],source_triangle=np.repeat(source_f,4))
    info=dict(source=origin,style='Plain fitted safety shorts. Matte pearl grey-blue, no original texture or accessories. One midpoint subdivision of the outside panel.',
        suggested_srgb='#C4C9DC',units='mm',body_sha256=hashlib.sha256(p.tobytes()).hexdigest(),rest_audit=audit)
    (ROOT/'Audit/shorts.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()

