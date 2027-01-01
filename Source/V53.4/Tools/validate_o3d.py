"""Read-only independent validation of the merged X1 shell, in millimetres.
Run with Python + NumPy + Open3D. Only writes Audit/open3d.json.
"""
import os,sys
sys.dont_write_bytecode=True
os.environ.setdefault('OMP_NUM_THREADS','2')
import io,hashlib,json
from pathlib import Path
from collections import defaultdict
import numpy as np
import open3d as o3d
ROOT=Path(__file__).resolve().parents[1]
REGIONS={0:'X1 原壳',1:'肩口与躯干',2:'腰胯',3:'手掌与指根',4:'腿部与双足'}
def load(path):
    content=path.read_bytes()
    with np.load(io.BytesIO(content),allow_pickle=False) as obj:
        return dict(obj),hashlib.sha256(content).hexdigest()

def stats(a):
    if not len(a):return []
    return np.percentile(a,[0,1,5,50,95,99,100]).round(7).tolist()
def bounds(p):
    return np.round([np.min(p,0),np.max(p,0)],4).tolist()

def boundaries(f,p):
    directed=np.c_[f.ravel(),np.roll(f,-1,axis=1).ravel()]
    ed,count=np.unique(np.sort(directed,axis=1),axis=0,return_counts=True)
    adj=defaultdict(list)
    for a,b in ed[count==1]:
        adj[int(a)].append(int(b));adj[int(b)].append(int(a))
    components=[];pending=set(adj)
    while pending:
        first=min(pending);pending.remove(first);ids=[first]
        for i in ids:
            for j in adj[i]:
                if j in pending:ids.append(j);pending.remove(j)
        edges=sum(len(adj[i])for i in ids)//2
        components.append(dict(edges=edges,closed_cycle=all(len(adj[i])==2 for i in ids),bounds_mm=bounds(p[ids]),
            perimeter_mm=round(.5*sum(float(np.linalg.norm(p[i]-p[j]))for i in ids for j in adj[i]),4),
            vertex_ids=sorted(ids)))
    return dict(edges=len(ed),boundary_edges=int((count==1).sum()),edges_with_over_two_faces=int((count>2).sum()),
                repeated_directed_edges=len(directed)-len(np.unique(directed,axis=0)),boundaries=components,
                euler_characteristic=len(p)-len(ed)+len(f))

def check(data,raw):
    p=np.asarray(data['p'],dtype='d');f=np.array(data['f'],dtype='i');t=np.asarray(data['tag'],int)
    q=raw['q'];G=raw['G']
    assert np.isfinite(p).all() and f.min()>=0 and f.max()<len(p) and len(t)==len(f)
    m=o3d.geometry.TriangleMesh(o3d.utility.Vector3dVector(p),o3d.utility.Vector3iVector(f))
    cluster,counts,areas=m.cluster_connected_triangles()
    verts=np.asarray(m.get_non_manifold_vertices())
    nonmanifold=np.asarray(m.get_non_manifold_edges(allow_boundary_edges=True))
    pairs=np.asarray(m.get_self_intersecting_triangles()).reshape(-1,2)
    info=dict(open3d=o3d.__version__,units='mm',vertices=len(p),triangles=len(f),
              unused_vertices=len(p)-len(np.unique(f)),duplicate_positions=len(p)-len(np.unique(p,axis=0)),
              duplicate_faces=len(f)-len(np.unique(np.sort(f,axis=1),axis=0)),vertex_manifold=bool(m.is_vertex_manifold()),
              edge_manifold_allow_boundary=bool(m.is_edge_manifold(allow_boundary_edges=True)),
              edge_manifold_closed=bool(m.is_edge_manifold(allow_boundary_edges=False)),
              orientable=bool(m.is_orientable()),watertight=bool(m.is_watertight()),
              nonmanifold_vertex_ids=verts.tolist(),nonmanifold_edges=nonmanifold.tolist(),
              connected_components=len(counts),component_faces=list(counts),component_areas_mm2=np.round(areas,4).tolist(),
              self_intersection_pairs=len(pairs),self_intersections_original_only=int(np.sum(np.all(t[pairs]==0,axis=1))),
              self_intersections_with_new_faces=int(np.sum(np.any(t[pairs]>0,axis=1))),
              pair_ids=pairs.tolist())
    info.update(boundaries(f,p))
    # Check the only opening against the raw upper neck rim, independently of stored neck ids.
    old=np.unique(G)
    base,inv=np.unique(q[old],axis=0,return_inverse=True)
    remap=inv.ravel()[np.searchsorted(old,G)]
    prior=boundaries(remap,base)
    neck=[b for b in prior['boundaries']if b['bounds_mm'][0][2]>1400]
    match=False
    if len(neck)==1 and len(info['boundaries'])==1:
        b=info['boundaries'][0]
        match=(b['closed_cycle'] and b['edges']==20 and np.array_equal(
            np.unique(p[b['vertex_ids']],axis=0),np.unique(base[neck[0]['vertex_ids']],axis=0)))
    orig=p[f[t==0]]
    equal=np.array_equal(orig,q[G])
    info.update(neck_is_only_opening=match,x1_openings=len(prior['boundaries']),x1_open_edges=prior['boundary_edges'],
                x1_triangles_expected=len(G),x1_triangles_actual=len(orig),x1_exact_face_corner_match=equal,
                x1_max_corner_delta_mm=float(np.linalg.norm(orig-q[G],axis=-1).max())if len(orig)==len(G)else None)
    tri=p[f];cen=tri.mean(1);e=np.roll(tri,-1,axis=1)-tri;L=np.linalg.norm(e,axis=2)
    area=.5*np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
    denom=np.maximum((L*L).sum(1),1.e-25);quality=4*np.sqrt(3)*area/denom
    U=e/np.maximum(1.e-25,L[...,None])
    minang=np.degrees(np.arccos(np.clip((-U*np.roll(U,1,axis=1)).sum(2),-1,1))).min(1)
    tiny=area<.1;sliver=(minang<10)|(quality<.15)
    bad=tiny|sliver
    info.update(quality_rules='Inspection flags only. Minimum triangle angle under 10 degrees, or 4*sqrt(3)*area/sum(edge_length^2) below 0.15, or area below 0.1 mm^2. Listed quantiles: 0, 1, 5, 50, 95, 99, 100%. Face ids are zero-based.',
                degenerate_faces=int(np.sum(area<=1.e-9)),new_tiny_faces=int(np.sum((t>0)&tiny)),new_slivers=int(np.sum((t>0)&sliver)),
                new_inspection_faces=int(np.sum((t>0)&bad)),quality={})
    def record(i):
        return dict(id=int(i),tag=int(t[i]),vertices=f[i].tolist(),center_mm=cen[i].round(3).tolist(),
                    min_angle_deg=round(float(minang[i]),4),area_mm2=round(float(area[i]),7),quality=round(float(quality[i]),5))
    for k in np.unique(t):
        ids=np.flatnonzero(t==k)
        small=ids[bad[ids]];worst=ids[np.argsort(minang[ids])[:5]]
        info['quality'][str(k)]=dict(region=REGIONS.get(k,'其他'),count=len(ids),area_mm2=stats(area[ids]),
             angle_deg=stats(minang[ids]),quality=stats(quality[ids]),inspection_count=len(small),
             inspection_bounds_mm=bounds(cen[small])if len(small)else None,worst_angles=[record(i) for i in worst],
             flagged=[record(i)for i in small]if k else [])
    # Narrow the new-face review list by hand side and physical bands.
    bands=[(1,-1e6,1150.,'躯干下部'),(1,1150.,1300.,'胸背'),(1,1300.,1e6,'肩颈'),
           (2,-1e6,1e6,'腰胯'),(3,-1e6,1e6,'手部'),(4,-1e6,140.,'足部'),
           (4,140.,350.,'小腿下部'),(4,350.,410.,'小腿接合带'),(4,410.,670.,'膝周与小腿上部'),
           (4,670.,1e6,'大腿')]
    info['new_review_regions']=[]
    for k,lo,hi,label in bands:
        for side in (-1,1):
            pick=bad&(t==k)&(cen[:,2]>=lo)&(cen[:,2]<hi)&(((cen[:,0]>=0) if side>0 else (cen[:,0]<0)))
            ids=np.flatnonzero(pick)
            if not len(ids):continue
            info['new_review_regions'].append(dict(region=label,tag=k,side='+X' if side>0 else '-X',
                count=len(ids),min_angle_deg=round(float(minang[pick].min()),5),
                centroid_bounds_mm=bounds(cen[pick]),face_ids=ids.tolist()))
    info['intersection_locations']=[[record(i),record(j)]for i,j in pairs]
    info['topology_and_lock_pass']=bool(equal and match and info['vertex_manifold'] and info['edge_manifold_allow_boundary']
         and info['orientable'] and len(counts)==1 and not len(pairs) and not info['repeated_directed_edges']
         and not info['degenerate_faces'] and not info['unused_vertices'] and not info['duplicate_faces'])
    return info

def main():
    result,sha=load(ROOT/'Temp/result.npz')
    raw,source=load(ROOT.parent/'V53.3/ProbeX/raw.npz')
    info=check(result,raw)
    info.update(result_sha256=sha,probe_sha256=source)
    output=ROOT/'Audit/open3d.json'
    output.write_text(json.dumps(info,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    print('Open3D',info['open3d'],'pass',info['topology_and_lock_pass'],'hits',info['self_intersection_pairs'],
          'components',info['connected_components'],'neck_only',info['neck_is_only_opening'],'exact',info['x1_exact_face_corner_match'])
    for key,v in info['quality'].items():
        print(v['region'],'flags',v['inspection_count'],'min_angle',v['angle_deg'][0],'min_area',v['area_mm2'][0],'bounds',v['inspection_bounds_mm'])
    print(output)
if __name__=='__main__':main()

