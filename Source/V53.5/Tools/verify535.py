"""Read-only verification of the saved V53.5 Blender scene. Run via blender -b --factory-startup -P Tools/verify535.py."""
import bpy,sys,numpy as np,hashlib,json,time
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
fn=next((R/'Blender').glob('*.blend'))
fingerprint=lambda:hashlib.sha256(fn.read_bytes()).hexdigest()
initial=fingerprint()
start=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False)
def scene(tag):
    s=next(s for s in bpy.data.scenes if s.get('trial')==tag)
    bpy.context.window.scene=s
    return s,{o.name.split(' / ')[-1]:o for o in s.objects if o.type=='MESH'}
def evaluate(s,k):
    s.frame_set(k)
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()
def data(o,dg):
    ev=o.evaluated_get(dg);mesh=ev.data
    p=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get('co',p.ravel())
    w=np.asarray(ev.matrix_world)
    mesh.calc_loop_triangles()
    f=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',f.ravel())
    return 1000.*(p@w[:3,:3].T+w[:3,3]),f
def bvh(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True,epsilon=0.)
def self_hits(tree,t):
    q=np.asarray(tree.overlap(tree),int).reshape(-1,2)
    q=q[q[:,0]<q[:,1]]
    return int(np.count_nonzero((t[q[:,0],:,None]!=t[q[:,1],None,:]).all((1,2))))
def mods(objects,tags):
    return {n:[dict(name=m.name,type=m.type,viewport=m.show_viewport,render=m.show_render)
            for m in objects[n].modifiers] for n in tags}
def stats(d,keys):
    return {n:dict(nonzero_frames=sum(r[n]>0 for r in d),sum_pairs=sum(r[n] for r in d),
                   max_pairs=max(r[n] for r in d)) for n in keys}
s,o=scene('T1')
gar='0937 0938 0939 0940 0943 0959 0960 0961 0963 Dress'.split()
tags=['0972','0973']+gar
def run_t1(s,o,force):
    if force:
        # In-memory test in this background process only. Do not save.
        for ob in s.objects:
            for mod in ob.modifiers:
                if not mod.show_viewport:mod.show_viewport=True
        bpy.context.view_layer.update()
    print('PASS', 'ALL_ON' if force else 'AS_SAVED',flush=True)
    config=mods(o,tags)
    disabled=[(n,m['name']) for n,k in config.items() for m in k if not m['viewport']]
    print('saved SHA',initial,'T1',s.name,'disabled',disabled,flush=True)
    print('modifiers',[(n,len(config[n])) for n in tags],flush=True)
    rows=[];areas=[];counts={n:set() for n in tags}
    for k in range(172):
        dg=evaluate(s,k)
        geom={n:data(o[n],dg) for n in tags}
        for n,(p,f) in geom.items():counts[n].add((len(p),len(f)))
        g={n:bvh(*u) for n,u in geom.items()}
        checks=[('body_'+n,'0972',n) for n in gar]+[('body_short','0972','0973'),('inner_short','Dress','0973'),('inner_coat','Dress','0940')]
        d=dict(frame=k)
        for name,a,b in checks:
            hits=g[a].overlap(g[b]);d[name]=len(hits)
            if hits:
                hit=np.array(hits);p,f=geom[b];xyz=p[f[hit[:,1]]].mean(1)
                areas.append(dict(frame=k,pair=name,count=len(hits),world_mm_face_centers_min=xyz.min(0).round(2).tolist(),
                              world_mm_face_centers_max=xyz.max(0).round(2).tolist(),sample_triangle_ids=hit[:5].tolist()))
        d['short_self']=self_hits(g['0973'],geom['0973'][1])
        rows.append(d)
        if k%20==0 or any(d[n] for n in d if n!='frame'):
            print('T1',k,round(time.monotonic()-start,1),{n:b for n,b in d.items() if n!='frame' and b},flush=True)
    summary=stats(rows,[n for n in rows[0] if n!='frame'])
    print('T1 SUMMARY',summary,flush=True)
    return dict(scene=s.name,modifier_state=config,disabled=disabled,frames=172,summary=summary,
        evaluated_vertex_triangle_counts={n:sorted(v) for n,v in counts.items()},hits=areas,rows=rows)
saved=run_t1(s,o,False)
all_on=run_t1(s,o,True)
report=dict(blend=fn.name,sha256=initial,blender=bpy.app.version_string,
    method='Saved viewport settings (T1) and a second in-memory test enabling all scene viewport modifiers (T1_all_enabled). Each frame uses evaluated world-space loop_triangles in mm. BVHTree epsilon 0. Shared-vertex pairs excluded for self checks. No export proxies.',
    T1=saved,T1_all_enabled=all_on)
bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False)
s,o=scene('G1')
print('G1',s.name,flush=True)
out=dict(scene=s.name,modifier_state=mods(o,['0009','0972','0973']),frames=[])
def norm(m):return np.linalg.norm(m,axis=-1)
for k in range(172):
    dg=evaluate(s,k)
    p,f=data(o['0972'],dg)
    h,t=data(o['0009'],dg)
    if k==0:
        rest=p.copy();top=f.copy()
        e,c=np.unique(np.sort(np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel())),1),axis=0,return_counts=True)
        ne=np.unique(e[c==1]);rg=[np.flatnonzero((p[:,0]*sg>0)&(p[:,2]<105)) for sg in (1,-1)]
        footcheck=[]
        for sg,r in zip((1,-1),rg):
            # Trace components below the distal cut in F000 to confirm separate toe tips.
            mask=(p[:,1] < -137.+.012*np.maximum(0.,np.abs(p[:,0])-61.)**2)&(p[:,2]<70)&(p[:,0]*sg>0)
            adj={int(a):[] for a in np.flatnonzero(mask)}
            for a,b in e[mask[e].all(1)]:adj[a].append(b);adj[b].append(a)
            groups=[]
            while adj:
                stack=[next(iter(adj))];u=[]
                while stack:
                    i=stack.pop()
                    if i in adj:stack.extend(adj.pop(i));u.append(i)
                groups.append(len(u))
            footcheck.append(dict(x_sign=sg,vertices_below_105mm=len(r),
                minimum=p[r].min(0).round(3).tolist(),maximum=p[r].max(0).round(3).tolist(),distal_cut_mm="y < -137 + 0.012*max(abs(x)-61,0)^2",distal_components=sorted(groups)))
        out.update(vertices=len(p),triangles=len(f),boundary_edges=int(sum(c==1)),boundary_vertices=len(ne),
            nonmanifold_edges=int(sum(c>2)),neck_rim_z_mm=[float(p[ne,2].min()),float(p[ne,2].max())],
            feet_F000=footcheck,armature=[m.object.name for m in o['0972'].modifiers if m.type=='ARMATURE' and m.object])
    assert np.array_equal(f,top)
    head=bvh(h,t)
    dist=[head.find_nearest(u)[3] for u in p[ne].tolist()]
    d=dict(frame=k,neck_max_mm=max(dist),foot_motion_max_mm=[float(norm(p[j]-rest[j]).max()) for j in rg])
    out['frames'].append(d)
    if k in [0,37,140,160,171]:print('G1',k,d,flush=True)
out['neck_max_mm']=max(d['neck_max_mm'] for d in out['frames'])
out['foot_motion_max_mm']=np.max([d['foot_motion_max_mm'] for d in out['frames']],axis=0).tolist()
print('G1 SUMMARY',{k:v for k,v in out.items()if k!='frames'},flush=True)
report.update(G1=out,unchanged_file_sha256=initial==fingerprint(),seconds=time.monotonic()-start)
(R/'Audit/verified535.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('SHA same',report['unchanged_file_sha256'],'time',report['seconds'],flush=True)

