"""Blender BVH checks for the entire trim set, including source garments, trims and body."""
import bpy,numpy as np,sys,json,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;R=D.parents[1]
prefix='inner'
pname='V51.2/Temp/fit-E2.npz' if prefix=='draft' else 'V52/Fit/fit-V52.npz'
with np.load(R/pname) as a:base={int(k[-4:]):a[k] for k in a.files}
with np.load(R/'V51.1/Temp/tri.npz')as a:tri={int(k):a[k]for k in a.files if k.isnumeric()}
with np.load(D/'trims.npz')as a:t=dict(a)
with np.load(D/'inner.npz')as a:t.update(dict(a))
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={k:tree(p,tri[k])for k,p in base.items()}
report={'outer_sha256':sha(D/'trims.npz'),'source':pname,'source_sha256':sha(R/pname),'trim_sha256':sha(D/(prefix+'.npz')),'meshes':{}}
new={}
for key in sorted(k[:-2]for k in t if k.endswith('_p')):
    p=t[key+'_p'];f=t[key+'_f'];src=int(t[key+'_source'])
    if f.shape[1]==4:
        # Verify both the explicit upload diagonal and actual Blender loop triangles.
        mesh=bpy.data.meshes.new('check')
        mesh.from_pydata(p.tolist(),[],f.tolist());mesh.update();mesh.calc_loop_triangles()
        if '--blender-triangles' in sys.argv:f=np.array([list(t.vertices)for t in mesh.loop_triangles])
        else:f=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]])
        bpy.data.meshes.remove(mesh)
    x,y,z=p[f].transpose(1,0,2);n=np.cross(y-x,z-x);area=np.linalg.norm(n,axis=1)*5.e5
    a=tree(p,f)
    def desc(indices):
        if not indices:return None
        xyz=p[f[indices]].mean(1)*1e3
        return [len(indices),[xyz.min(0).round(1).tolist(),xyz.max(0).round(1).tolist()],indices[:5]]
    pairs=[i for i,j in a.overlap(a)if i<j and not set(f[i])&set(f[j])]
    contacts={str(k):desc([i for i,j in a.overlap(b)])for k,b in {**old,**new}.items()}
    contacts={k:v for k,v in contacts.items()if v}
    if pairs:contacts[key]=desc(pairs)
    dist=np.array([old[src].find_nearest(v.tolist())[3]*1e3 for v in p])
    print(key,'area',round(float(area.min()),5),'gap',np.percentile(dist,[0,50,100]).round(3).tolist(),'overlaps',contacts)
    report['meshes'][key]=dict(support=src,count=len(p),triangles=len(f),min_area_mm2=float(area.min()),support_gap_min_med_max_mm=np.percentile(dist,[0,50,100]).round(4).tolist(),hits=contacts)
    target=t[key+'_target']
    support=(base[src].astype(float)[tri[src][target[:,0].astype(int)]]*target[:,1:,None]).sum(1)
    turned=int(np.sum((n*(p-support)[f].mean(1)).sum(1)<=0))
    assert turned==0
    report['meshes'][key]['inward_or_degenerate']=turned
    new[key]=a
report['passes']=all(not v['hits'] and v['min_area_mm2']>0 for v in report['meshes'].values())
report['triangulation']='blender' if '--blender-triangles' in sys.argv else '0-2'
(D/(prefix+('-blender.json' if '--blender-triangles' in sys.argv else '-static.json'))).write_text(json.dumps(report,indent=1),'utf8')

