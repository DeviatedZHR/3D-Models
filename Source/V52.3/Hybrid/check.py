"""Check G0. Blender --background --factory-startup --offline-mode -P check.py
Standalone mode checks the supplied meshes. --full additionally opens V52.2 in memory.
"""
import bpy, sys, json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hybrid import D, REF, G0, inputs, compose, sha

report = {'blender':bpy.app.version_string,'source':sha(G0)}
assert report['source'] == json.loads((D/'source.json').read_bytes())['sha256']
with np.load(G0,allow_pickle=False) as src:
    own = dict(src)

def tree(g):
    q,f = g
    return BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)

def self_hits(t,f):
    return [(i,j) for i,j in t.overlap(t) if i<j and not set(f[i]).intersection(f[j])]

def local_checks(own):
    meshes = {key:(own[key+'_p'].astype(float)*1000,own[key+'_f']) for key in ('Body','Dress')}
    trees = {key:tree(g) for key,g in meshes.items()}
    for k,t in trees.items():
        hits = self_hits(t, meshes[k][1])
        assert not hits, (k,hits[:3])
        report[k+'_self'] = len(hits)
    hit = trees['Body'].overlap(trees['Dress'])
    assert not hit, hit[:3]
    report['dress_skin_hits'] = len(hit)
    verts = meshes['Dress'][0]
    vdist = np.array([trees['Body'].find_nearest(pt.tolist())[3] for pt in verts])
    moved = own['Dress_ids']
    i = moved[np.argmin(vdist[moved])]
    report['dress_vertex_to_body_mm'] = dict(all_min=float(vdist.min()),all_min_vertex=int(vdist.argmin()),
        moved_min=float(vdist[i]),moved_min_vertex=int(i),
        moved_p05_p50_p95=np.percentile(vdist[moved],[5,50,95]).tolist())
    return trees

def readco(seq):
    arr = np.empty((len(seq),3),'f')
    seq.foreach_get('co',arr.ravel())
    return arr

def id_of(o):
    if 'Game_' in o.name:return o.name[-4:]
    if o.name.endswith('_Dress'):return 'Dress'
    return o.name.replace('V521_','')

def scan(scene):
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    out = {}
    for obj in scene.objects:
        if obj.type!='MESH': continue
        o = obj.evaluated_get(depsgraph)
        m = o.data
        wm = np.array(o.matrix_world)
        p = readco(m.vertices).astype(float) @ wm[:3,:3].T + wm[:3,3]
        m.calc_loop_triangles()
        f = np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',f.ravel())
        key = id_of(obj)
        assert key not in out
        out[key] = (p,f)
    assert len(out)==126
    return out

def crossing(meshes):
    trees = {k:tree(m) for k,m in meshes.items()}
    indices = {}
    for k in ['0972','Dress']:
        for j in sorted(meshes):
            if k=='Dress' and j=='0972':continue
            hits = self_hits(trees[k],meshes[k][1]) if k==j else trees[k].overlap(trees[j])
            if hits:indices[k+'/'+j] = set(hits)
    return indices

def station(g,x,z,rear=False):
    sign = 1 if rear else -1
    def yn(t):
        cast = t.ray_cast((x,sign*260,z),(0,-sign,0))[0]
        assert cast is not None,(x,z)
        return cast[1]
    y = list(map(yn,g))
    return dict(x=x,z=z,rear=rear,y=y,intervals_mm=(sign*np.diff(y)).tolist())

def full():
    refs = inputs()
    expected,stats = compose(refs)
    assert set(own)==set(expected) and all(np.array_equal(v,own[k]) for k,v in expected.items())
    source = REF/'Blender/V52.2-基石少女.blend'
    assert sha(source)=='3fded6bd52ccfcd5a7f6f070f1e5b26d00faf81ec8bae584b4216c1f5872a764'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene = next(s for s in bpy.data.scenes if s.name.startswith('01 ') and s['candidate']=='F2')
    bpy.context.window.scene = scene
    scene.frame_set(1)
    baseline = scan(scene)
    for name,idx,source_key,coord in [('Body','0972','Body/F2','Game_0972'),('Dress','Dress','White/F2','Dress_p')]:
        obj = next(o for o in scene.objects if o.type=='MESH' and id_of(o)==idx)
        m = obj.data
        target = own[name+'_p']
        d = target.astype(float)-refs[source_key][coord]
        if m.shape_keys:
            for b in m.shape_keys.key_blocks:
                b.data.foreach_set('co',(readco(b.data)+d).astype('f').ravel())
            m.shape_keys.update_tag()
            m.vertices.foreach_set('co',readco(m.shape_keys.key_blocks[0].data).ravel())
        else:
            m.vertices.foreach_set('co',target.ravel())
        if idx=='0972':
            m.attributes['V43_CollarRest'].data.foreach_set('vector',target.ravel())
            assert m.attributes['V522_CollarGuide']
        else:
            assert 'Panel' in m.uv_layers and 'Cut' in m.uv_layers
        m.update()
    now = scan(scene)
    for idx,name in [('0972','Body'),('Dress','Dress')]:
        err = np.linalg.norm(now[idx][0]-own[name+'_p'],axis=1)*1000
        report[name+'_evaluated_error_mm'] = float(err.max())
        assert err.max()<.001
        assert np.array_equal(now[idx][1],own[name+'_f'])
    for obj in baseline:
        if obj in ('0972','Dress'):continue
        assert np.array_equal(baseline[obj][0],now[obj][0])
    prev = crossing(baseline)
    cur = crossing(now)
    new = {k:len(v-prev.get(k,set())) for k,v in cur.items() if v-prev.get(k,set())}
    assert not new,new
    report['blender_F2_assembly'] = dict(meshes=len(baseline),tested_pairs=2*len(baseline)-1,
        baseline_triangle_contacts={k:len(v) for k,v in prev.items()},
        hybrid_triangle_contacts={k:len(v) for k,v in cur.items()},new_triangle_contacts=new)
    assert not any('Dress' in k for k in cur)
    report['stations_mm'] = {}
    for v in ('F2','G0','F3'):
        g = now if v=='G0' else {idx:(refs['Mapping/'+v][idx+'_p'],refs['Mapping/'+v][idx+'_f']) for idx in ['0972','Dress','0940']}
        t = [tree((g[idx][0]*1000,g[idx][1])) for idx in ['0972','Dress','0940']]
        report['stations_mm'][v] = [station(t,35,1260),station(t,50,1255),station(t,1,1293),station(t[:2],40,1340,True)]
    for i,actual in enumerate(report['stations_mm']['G0']):
        reference = report['stations_mm']['F2' if actual['rear'] else 'F3'][i]
        assert np.max(abs(np.array(actual['y'])-reference['y'])) < .001

local_checks(own)
if '--full' in sys.argv:
    full()
    if '--report' in sys.argv:
        with (D/'check.json').open('x',encoding='utf8') as dst:
            json.dump(report,dst,indent=2)
print(json.dumps(report,indent=2))
