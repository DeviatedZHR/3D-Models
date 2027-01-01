"""Run in background Blender. Evaluate frozen skin and fitted safety shorts using
the original F000-based bone transforms with the exact bind-space conversion.
"""
from mathutils.bvhtree import BVHTree
import numpy as np,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];T=root/'Temp'
r=np.load(T/'rig.npz');bones=np.load(T/'bones.npz');b=np.load(T/'shortbind.npz');s=np.load(T/'shorts.npz')
M=bones['M'];bind=bones['bind']
assert np.array_equal(r['names'],bones['names'])
p=np.load(T/'body.npy');p[p[:,2]>1370]=r['p'][p[:,2]>1370]
f=r['f'];v=s['p'];u=s['f']
def bindspace(p,idx,ws):
    A=np.einsum('nk,nkij->nij',ws,bind[idx])
    return np.linalg.solve(A[:,:3,:3],(p-A[:,:3,3])[:,:,None])[:,:,0]
def pose(p,idx,ws,k):
    A=np.einsum('nk,nkij->nij',ws,(M[k]@bind)[idx])
    return np.einsum('nij,nj->ni',A[:,:3,:3],p)+A[:,:3,3]
def bvh(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
pi,pw=r['idx'],r['ws'];vi,vw=b['idx'],b['ws']
pb=bindspace(p,pi,pw);vb=bindspace(v,vi,vw)
assert abs(pose(vb,vi,vw,0)-v).max()<1e-7
edges=np.unique(np.sort(np.column_stack((u.ravel(),np.roll(u,-1,axis=1).ravel())),1),axis=0)
def leng(v):
    return np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1)
ref=leng(v)
hashes={fn:hashlib.sha256((T/fn).read_bytes()).hexdigest() for fn in ('body.npy','bones.npz','rig.npz','shortbind.npz','shorts.npz')}
res=[]
for k in range(len(M)):
    a=pose(pb,pi,pw,k);c=pose(vb,vi,vw,k)
    A=bvh(a,f);C=bvh(c,u)
    pairs=A.overlap(C)
    hits=[(i,j) for i,j in C.overlap(C) if i<j and not np.isin(u[i],u[j]).any()]
    ratio=leng(c)/ref
    record=dict(frame=k,body_pairs=len(pairs),self_pairs=len(hits),
                ratio_min=float(np.min(ratio)),ratio_median=float(np.median(ratio)),
                ratio_p99=float(np.percentile(ratio,99)),ratio_max=float(np.max(ratio)))
    if k in (0,37,85,130,137,140,143,160,171):
        record['closest_vertex_to_skin_mm']=min(A.find_nearest(w)[3] for w in c.tolist())
        print(record,flush=True)
    res.append(record)
report=dict(mode='Full skin and unthickened shorts. Rest points converted by inverse weighted bind. Each frame uses linear blend skinning of M @ bind. Blender BVH tests triangle pairs excluding shared vertices for self. Length ratios to F000. No pose corrections or cloth solve.',
            inputs_sha256=hashes,frames=len(res),self_pairs_sum=sum(i['self_pairs'] for i in res),
            body_pairs_sum=sum(i['body_pairs'] for i in res),max_edge_ratio=max(i['ratio_max'] for i in res),
            max_p99_ratio=max(i['ratio_p99'] for i in res),frame_stats=res)
print({k:v for k,v in report.items() if k not in ('frame_stats','inputs_sha256')},flush=True)
(root/'Audit'/'shortbind535.json').write_text(json.dumps(report,indent=2),encoding='utf8')

