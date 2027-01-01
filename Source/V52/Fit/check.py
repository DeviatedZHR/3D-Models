"""Static mesh diagnostics only. Run locally in the project with
blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 -P V52/Fit/check.py
Pass -- --partial to read the ready subset. No source edits, posing, binding or simulation.
"""
from pathlib import Path
from itertools import combinations_with_replacement
from hashlib import sha256
import sys,json
import numpy as np
from mathutils.bvhtree import BVHTree
import bpy

out=Path(__file__).resolve().parent
study=out.parent
root=study.parent
tri=root/'V51.1/Temp/tri.npz'
bridge=root/'V50.1/Blender/bridge.npz'
control=root/'V51.2/Temp/fit-E2.npz'
read=lambda p:json.loads(p.read_bytes())
digest=lambda p:sha256(p.read_bytes()).hexdigest()
with np.load(tri) as ar:F={int(k):ar[k] for k in ar.files if k.isnumeric()}
with np.load(bridge) as ar:seams={k:ar[k] for k in ['joined','anchors974','anchors975']}
assert [len(v) for v in seams.values()]==[231,43,24]
main=[937,938,939,940,943,944,946,947,973,974,975]
between=[(975,940),(946,940),(975,946),(973,946),(973,975),(975,938),(975,939),(975,943),(946,938),(946,939),(944,946),(944,940),(944,975),(944,973),(940,973)]
# Match the V51.1 static triangle data checked against the probe of the V50.1 game mesh.
ref=read(root/'V51.1/MotionProbe/results.json')
assert digest(control)==read(root/'V51.2/Audit/design.json')['E2']['sha256']
for i in [972]+main:
    assert sha256(F[i].tobytes()).hexdigest()==ref['mesh'][f'Game_{i:04d}']['faces_sha256']
def load(path):
    with np.load(path,allow_pickle=False) as ar:
        p={int(k[-4:]):ar[k].astype(float) for k in ar.files}
    assert set(p)==set(F) and all(a.shape[1:]==(3,) and np.isfinite(a).all() and F[i].min()>=0 and F[i].max()<len(a) for i,a in p.items())
    return p
base=load(control)
scope=sorted(i for i in F if not (9<=i<=558 or 959<=i<=966))
pairs=list(combinations_with_replacement(scope,2))
name=lambda i,j:f'{min(i,j):04d}-{max(i,j):04d}'
critical={name(i,972) for i in main}|{name(i,i) for i in main}|{name(i,j) for i,j in between}
assert len(critical)==37
def points(v):return (1000*np.asarray(v,float)).round(4).tolist()
def labels(p):
    def dist(i,a,j,b):return np.linalg.norm(p[i][a]-p[j][b])*1000
    report={}
    for k,slots in seams.items():
        d=np.array([dist(*s) if k=='joined' else dist(int(k[-3:]),*s) for s in slots])
        report[k]=dict(count=len(d),max_mm=float(d.max()),nonzero=int((d>0).sum()),worst_slot=slots[d.argmax()].tolist() if d.max()>0 else None)
    return report
def hit(i,j,tree,p):
    q=tree[i].overlap(tree[j])
    if i==j:
        # Skip shared-index contacts and UV-split neighbours within 2 micrometres.
        a=np.asarray([(u,v) for u,v in q if u<v],int).reshape(-1,2)
        if not len(a):return set()
        faces=p[i][F[i]]
        d=faces[a[:,0],:,None,:]-faces[a[:,1],None,:,:]
        a=a[np.min((d*d).sum(3),axis=(1,2))>4e-12]
        return set(map(tuple,a.tolist()))
    return set(q)
def site(i,j,q,p):
    if not q:return None
    a,b=np.array(sorted(q)).T
    x=p[i][F[i][a]]
    y=p[j][F[j][b]]
    centre=(np.maximum(x.min(1),y.min(1))+np.minimum(x.max(1),y.max(1)))*.5
    return dict(count=len(q),centre_range_mm=points([centre.min(0),centre.max(0)]),
        example_triangles=sorted(q)[:5],example_mm=points(centre[:5]))
def proximity(i,p,body):
    # Vertex samples only. Sign heuristic agrees with V51.1. No claim about cloth thickness.
    d=np.empty(len(p[i]))
    inside=[]
    for u,v in enumerate(p[i]):
        pt,n,_,dis=body.find_nearest(v.tolist())
        d[u]=dis
        if dis>1e-6 and np.dot(v-np.asarray(pt),np.asarray(n))<0:
            score=0
            for axis in ((1,.17,-.21),(-.33,1,.18),(.13,.23,1)):
                _,vec,ix,_=body.ray_cast(v.tolist(),axis)
                score+=int(ix is not None and np.array(vec)@axis>0)
            if score>=2:
                d[u]=-dis
                inside.append(u)
    worst=int(d.argmin())
    return dict(min_mm=round(float(d[worst])*1000,4),p05_mm=round(float(np.percentile(d,5))*1000,4),
        worst_v=worst,worst_mm=points(p[i][worst]),inside_ids=inside)
def deformation(i,p):
    a=base[i][F[i]];b=p[i][F[i]]
    def normal(x):return np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
    n0=normal(a);n1=normal(b)
    turn=np.flatnonzero((n0*n1).sum(1)<0)
    area=np.linalg.norm(n0[turn],axis=1)*5e5
    d=np.linalg.norm(p[i]-base[i],axis=1)
    return dict(moved=int((d>0).sum()),max_mm=round(float(1000*d.max()),6),
        turned_over_90_deg=len(turn),largest_turned_base_area_mm2=float(area.max(initial=0)),example_ids=turn[:5].tolist())
report=dict(version='V52',scope='Static comparison only. No rig change, clips, simulation or runtime evaluation.',
    blender=bpy.app.version_string,source_sha256={str(p.relative_to(root).as_posix()):digest(p) for p in [control,tri,bridge]},
    criteria='Blender BVH, float coordinates in metres, epsilon zero. Counts are triangle pairs, not depth. For self checks exclude shared/coincident vertices within 0.002 mm. Other overlapping cloth, overlapping ornaments and seams may have designed contacts. Changes at existing contacts identify face-pair turnover, not necessarily a new contact. New object pair means E2 had no detections in that object pair. Example coordinates are centres of overlapping triangle bounding boxes. Clearance uses garment vertices and the body surface with sign from nearest face and majority-ray check.',
    core_body_vs=main,core_between=between,core_self=main,
    extra_screen='All combinations including self over scope_ids. Includes body, waist loops, ribbons, star, chain, collar and fasteners. Excludes head elements 9-558 and shoes/socks 959-966.',
    scope_ids=scope,object_pair_count=len(pairs),variants={})
controls={}
tags=('E2','V52')
for tag in tags:
    path=control if tag=='E2' else out/'fit-V52.npz'
    if not path.exists() and '--partial' in sys.argv and tag!='E2':continue
    p=load(path)
    assert all(base[i].shape==p[i].shape for i in F)
    changed=[i for i in sorted(F) if not np.array_equal(base[i],p[i])]
    if tag=='E2':assert not changed,'E2 is not identical to V51.2'
    assert 972 not in changed
    item=report['variants'][tag]=dict(source_sha256=digest(path),inputs=len(p),changed_ids=changed,
        seam=labels(p),core={},supplemental={},delta_vs_E2={},deformation={i:deformation(i,p) for i in changed})
    trees={i:BVHTree.FromPolygons(p[i].tolist(),F[i].tolist(),all_triangles=True,epsilon=0.) for i in scope}
    introduced=[]
    for i,j in pairs:
        key=name(i,j)
        q=hit(i,j,trees,p)
        if tag=='E2':controls[key]=q
        if key in critical:item['core'][key]=len(q)
        elif q:item['supplemental'][key]=len(q)
        old=controls[key]
        if not old and q:introduced.append(key)
        if q!=old or (key in critical and q):
            item['delta_vs_E2'][key]=dict(E2=len(old),current=len(q),removed=len(old-q),added=len(q-old),sites=site(i,j,q-old,p))
    item['totals']=dict(body_cloth=sum(item['core'][name(i,972)] for i in main),
        cloth_cloth=sum(item['core'][name(i,j)] for i,j in between),
        cloth_self=sum(item['core'][name(i,i)] for i in main),body_self=item['supplemental'].get('0972-0972',0),
        supplemental_pairs_with_contacts=len(item['supplemental']),new_object_pairs=introduced)
    item['vertex_clearance']={i:proximity(i,p,trees[972]) for i in main+[952,953]}
    if tag=='E2':
        assert all(abs(item['vertex_clearance'][i]['min_mm']-read(root/'V51.2/Audit/static-geometry.json')['variants']['E2']['vertex_clearance'][str(i)]['min_mm'])<0.001 for i in main)
    print(tag,item['totals'],'seam max mm',max(v['max_mm'] for v in item['seam'].values()),'changed',len(changed),flush=True)
    for k,t in item['delta_vs_E2'].items():
        if t['added'] and (k in critical or '0972' in k or not t['E2']):print('Inspect',k,t['E2'],t['current'],t['sites']['example_mm'][0])
    del trees
report['complete']=list(report['variants'])==list(tags)
(out/'static-geometry.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
