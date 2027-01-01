"""Blender -b -P Temp/thighsock.py. V53.5 static intersections."""
from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from kit535 import *
from mathutils.bvhtree import BVHTree
def mesh(p,f):
    ids,inv=np.unique(f,return_inverse=True)
    return BVHTree.FromPolygons((p[ids]*.001).tolist(),inv.reshape(f.shape).tolist(),all_triangles=True)
P=body()
t=T[P[T,2].min(1)<530]
B=mesh(P,t)
def cloud(points,tri,detail=False):
    pts=points[tri]
    U=np.vstack([pts.mean(1),points[np.unique(tri)],points[edges(tri)].mean(1)])
    if detail:
        U=np.vstack([U]+[np.einsum('ijk,j->ik',pts,np.roll([.6,.2,.2],i)) for i in range(3)])
    return U
def scan(w,name):
    mats=(sock+' '+shoe).split()
    f={k:F[fl==k] for k in mats}
    trees={k:mesh(w,u)for k,u in f.items()}
    rows={}
    for k,u in f.items():
        ij=np.array(trees[k].overlap(B),int).reshape(-1,2)
        tri=u[ij[:,0]]
        if len(ij):print(name,'body',k,len(ij),'z',w[tri,2].min().round(1),w[tri,2].max().round(1))
        rows['body_'+k]=dict(n=len(ij),ncloth=int(len(np.unique(ij[:,0]))),nbody=int(len(np.unique(ij[:,1]))),above_110=int((w[tri,2].max(1)>110).sum()))
        if len(tri):rows['body_'+k]['touched_cloth_triangle_z_extents_mm']=[float(w[tri,2].min()),float(w[tri,2].max())]
        uix=np.unique(u)
        # Disregard neighboring faces and UV seam duplicates for self-tests.
        pair=np.array(trees[k].overlap(trees[k]),int).reshape(-1,2)
        pair=pair[pair[:,0]<pair[:,1]]
        m=np.zeros(len(w),int)
        m[uix]=np.unique(v[uix].round(3),axis=0,return_inverse=True)[1].ravel()
        pair=pair[~(m[u[pair[:,0]]][:,:,None]==m[u[pair[:,1]]][:,None,:]).any((1,2))]
        print(name,k,'self',len(pair))
        rows['self_'+k]=dict(n=len(pair))
        if k in ['0959','0960']:
            pts=cloud(w,u,True)
            vals=[]
            for point in pts:
                pos,n,idx,r=B.find_nearest(point*.001)
                vals.append(np.sign(np.dot(np.array(n),point-np.array(pos)*1000))*r*1000)
            vals=np.asarray(vals)
            rows['body_'+k]['sampled_skin_clearance_mm_min_p05_p50_p95']=np.percentile(vals,[0,5,50,95]).tolist()
            rows['body_'+k]['nsamples']=len(vals)
            print(name,'clearance',k,np.percentile(vals,[0,5,50,95]).round(3))
        if k in ['0965','0966']:
            cloth='0959' if k=='0965' else '0960'
            pts=cloud(w,u)
            hand=[trees[cloth].find_nearest(q*.001)[3]*1000 for q in pts]
            rows['mount_'+k]=np.percentile(hand,[0,50,100]).tolist()
            print(name,'star',k,np.round(rows['mount_'+k],3))
    for k,l in [('0959','0965'),('0960','0966'),('0961','0959'),('0963','0960'),('0959','0960'),('0961','0962'),('0963','0964')]:
        ij=np.array(trees[k].overlap(trees[l]),int).reshape(-1,2)
        tri=f[k][ij[:,0]]
        print(name,k,l,len(ij))
        rows[k+'_'+l]=dict(n=len(ij))
    return rows
rows=dict(method='Blender BVH, static triangle-pair counts before any occlusion mask. Self counts exclude triangles sharing a vertex after 0.001mm positional weld. Skin clearance is nearest-triangle signed distance sampled at mesh vertices, edge midpoints, face centroids and three interior points per face. Ornament mount values are min, median and max nearest-sock distance in mm.')
rows['source']=scan(v,'raw')
D=np.load(U/'socks.npy')
rows['fitted']=scan(v+D,'fit')
rows['array_sha256']=hashlib.sha256(D.tobytes()).hexdigest()
(A/'socks535.json').write_text(json.dumps(rows,indent=2),'utf8')

