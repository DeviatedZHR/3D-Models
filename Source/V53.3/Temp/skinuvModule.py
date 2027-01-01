"""V54 body UV. Non-destructive construction on a disposable coordinate and topology copy."""
import bpy
import numpy as np
from collections import defaultdict,Counter
from heapq import heappop,heappush

def unit(q):return q/np.maximum(1.e-16,np.linalg.norm(q,axis=-1,keepdims=True))
def cuts(m):
    # All chart rules refer to the stored rest shape, with units converted to mm.
    p=np.array([v.co[:] for v in m.vertices])*1000.
    f=np.array([a.center[:] for a in m.polygons])*1000.
    n=np.array([a.normal[:] for a in m.polygons])
    e=np.array([a.vertices[:] for a in m.edges],int)
    side=np.where(f[:,0]<0,1,0)
    sg=1-2*side
    x,y,z=abs(f[:,0]),f[:,1],f[:,2]
    axis=unit(np.array([.678,0.,-.735]))
    t=(x-108)*axis[0]+(z-1340)*axis[2]
    nb=[[] for _ in f]; ef=[[]for _ in e]
    for face in m.polygons:
        for i in face.loop_indices:ef[m.loops[i].edge_index].append(face.index)
    assert all(len(v)==2 for v in ef),'Expected a closed skin mesh'
    ef=np.array(ef)
    for a,b in ef:nb[a].append(b);nb[b].append(a)
    nm=n.copy()
    for _ in range(2):
        avg=np.zeros_like(n);np.add.at(avg,ef[:,0],nm[ef[:,1]]);np.add.at(avg,ef[:,1],nm[ef[:,0]])
        nm=unit(avg+2.5*nm)
    # Front and back trunk, closed neck cap, two limb cylinders per side.
    lab=np.where(nm[:,1]<0,1,2)
    lab[z>1484.99]=3
    leg=(z<852)
    lab[leg]=10+side[leg]
    arm=(t>96)&(x>134)&((z>1080)|(x>215))
    lab[arm]=20+side[arm]
    foot=z<136
    bottom=nm[:,2]<-.25
    lab[foot]=30+side[foot]*2+bottom[foot].astype(int)
    hand=arm & (t>445)
    palm=nm[:,0]*sg*.916+nm[:,2]*.4
    thumb=(y<-22)&(z<982)
    palm[thumb]=.63*nm[thumb,0]*sg[thumb]-.76*nm[thumb,1]+.17*nm[thumb,2]
    lab[hand]=40+side[hand]*2+(palm[hand]>0).astype(int)
    # Stagger two natural knuckle creases on each palm and its dorsal side.
    h=.408*(x-412.7)-.913*(z-1008.6)
    index=(y<-6.)&(y>-25.)
    middle=(y>=-6.)&(y<10.+np.maximum(h-96.,0.)*.20)
    ring=(y>=10.+np.maximum(h-96.,0.)*.20)&(y<24.+np.maximum(h-76.,0.)*.16)
    small=y>=24.+np.maximum(h-76.,0.)*.16
    finger=hand&(h>=69.)
    for j,which in enumerate((index,ring)):
        mask=finger&which
        lab[mask]+=4+4*j
    # Remove tiny detached patches arising from face normals near knuckles and skin folds.
    for rep in range(3):
        todo=set(range(len(f)))
        while todo:
            root=todo.pop();ids=[root]
            for a in ids:
                for b in nb[a]:
                    if b in todo and lab[b]==lab[root]:
                        todo.remove(b);ids.append(b)
            if len(ids)<18:
                count=Counter(lab[b] for a in ids for b in nb[a] if lab[b]!=lab[a])
                if count:lab[ids]=count.most_common(1)[0][0]
    seam=lab[ef[:,0]]!=lab[ef[:,1]]
    edge_len=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    mid=.5*(p[e[:,0]]+p[e[:,1]])
    for k,start,end in [(10,30,1),(11,32,1),(20,40,1),(21,42,1)]:
        # Join the two cuff loops with a geodesic tucked toward the body.
        a=(lab[ef[:,0]]==k)|(lab[ef[:,1]]==k)
        bottom=np.isin(lab[ef],[start,start+1]).any(1)
        top=np.isin(lab[ef],[1,2]).any(1)
        src=set(e[a&bottom].ravel());dst=set(e[a&top].ravel())
        if k>=20:
            penalty=np.abs(mid[:,1]-11)/14+np.maximum(0,(abs(mid[:,0])-108)*.735+(mid[:,2]-1340)*.678+5)/7
        else:
            penalty=np.abs(mid[:,1]-9)/22+np.maximum(0,abs(mid[:,0])-65.)/12
        price=edge_len*(1.+.76*penalty**2)
        adj=defaultdict(list)
        for j in np.flatnonzero(a&~seam):
            l,r=e[j];adj[l].append((r,j));adj[r].append((l,j))
        todo=[(0,int(v)) for v in sorted(src)]
        dist={v:0 for v in src};prev={}
        while todo:
            s,v=heappop(todo)
            if s>dist[v]:continue
            if v in dst:break
            for b,j in adj[v]:
                alt=s+price[j]
                if alt<dist.get(b,1.e30):
                    dist[b]=alt;prev[b]=(v,j);heappush(todo,(alt,b))
        assert v in dst
        while v not in src:
            v,j=prev[v];seam[j]=True
    return seam,lab,ef

def run(m,method='ANGLE_BASED'):
    seam,lab,ef=cuts(m)
    m.edges.foreach_set('use_seam',seam)
    m.uv_layers.new(name='Skin54')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method=method,correct_aspect=False,margin_method='SCALED',margin=.001,no_flip=True,iterations=18)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(shape_method='CONCAVE',margin_method='ADD',margin=.0021,rotate_method='CARDINAL')
    bpy.ops.object.mode_set(mode='OBJECT')
    return lab,ef,seam

def cross(v,w):return v[...,0]*w[...,1]-v[...,1]*w[...,0]
def overlaps(uv):
    # Exact broad phase on a uniform grid, then positive-area overlap by separating axes.
    n=len(uv);pairs=[];cells=defaultdict(list)
    lo=np.floor(uv.min(1)*128).astype(int);hi=np.floor(uv.max(1)*128).astype(int)
    for i,((a,b),(c,d)) in enumerate(zip(lo,hi)):
        for x in range(a,c+1):
            for y in range(b,d+1):cells[(x,y)].append(i)
    for ids in cells.values():
        for j,v in enumerate(ids):
            if j:pairs.extend([i*n+v for i in ids[:j]])
    codes=np.unique(np.array(pairs,dtype='i8'))
    for iz in (0,1):
        a,b=codes//n,codes%n
        u,v=uv[a],uv[b]
        if iz:u,v=v,u
        # All triangles have positive orientation. A shared edge alone is not interior overlap.
        for i in range(3):
            d=cross((u[:,(i+1)%3]-u[:,i])[:,None],v-u[:,i:i+1])
            inside=np.max(d,axis=1)>1.e-16
            codes=codes[inside];u,v=u[inside],v[inside]
    return np.c_[codes//n,codes%n]

def inspect(m,flat,seam,ef):
    m.calc_loop_triangles()
    li=np.array([a.loops[:] for a in m.loop_triangles])
    vi=np.array([a.vertices[:] for a in m.loop_triangles])
    xyz=np.array([v.co[:] for v in m.vertices])*1000.
    uv=flat[li];p=xyz[vi]
    du=uv[:,1:]-uv[:,:1];dp=p[:,1:]-p[:,:1]
    ar=cross(du[:,0],du[:,1])
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    assert (ar>1.e-13).all(),('Nonpositive UV area',ar.min(),int((ar<=1.e-13).sum()))
    pairs=overlaps(uv)
    assert not len(pairs),('Overlapping UV triangles',pairs[:10])
    singular=np.linalg.svd(np.linalg.inv(du)@dp,compute_uv=False)
    ratio=singular[:,0]/singular[:,1]
    assert np.isfinite(ratio).all()
    adj=[[]for _ in m.polygons]
    for a,b in ef[~seam]:adj[a].append(b);adj[b].append(a)
    todo=set(range(len(adj)));islands=[]
    while todo:
        group=[todo.pop()]
        for i in group:
            for j in adj[i]:
                if j in todo:todo.remove(j);group.append(j)
        islands.append(len(group))
    areas=np.linalg.norm(np.cross(dp[:,0],dp[:,1]),axis=1)
    texel=2048.*np.sqrt(ar/areas)
    return dict(uv_name='Skin54',method='ANGLE_BASED',pack='CONCAVE / CARDINAL',islands=len(islands),faces_per_island=sorted(islands),
                seam_edges=int(seam.sum()),triangles=len(li),overlap_pairs=int(len(pairs)),flipped=int((ar<0).sum()),
                degenerate=int((abs(ar)<1.e-13).sum()),coverage_pct=float(50.*ar.sum()),min_uv_area=float(ar.min()*.5),
                stretch_median=float(np.median(ratio)),stretch_p95=float(np.percentile(ratio,95)),stretch_max=float(np.max(ratio)),
                uv_min=flat.min(0).tolist(),uv_max=flat.max(0).tolist(),texels_per_mm_2k_p05_p50_p95=np.percentile(texel,[5,50,95]).tolist(),
                criteria='Basis loop triangles. Positive area UV overlap by separating axes. Stretch is max/min singular value of triangle UV to surface mapping.')
def apply(o):
    """Add one verified UV map to an unwrapped-data-free 0972 object in Object mode."""
    src=o.data;ctx=bpy.context;vl=ctx.view_layer
    if len(src.uv_layers):raise ValueError('Expected an unwrapped-data-free 0972 body')
    if len(src.vertices)!=12457 or len(src.polygons)!=14726 or ctx.mode!='OBJECT':raise ValueError('Expected 0972 in Object mode')
    old=vl.objects.active;prior=list(ctx.selected_objects)
    for obj in prior:obj.select_set(False)
    m=src.copy();temp=bpy.data.objects.new('UV 0972 temp',m)
    try:
        ctx.scene.collection.objects.link(temp);vl.objects.active=temp;temp.select_set(True)
        m.update()
        lab,ef,seam=run(m)
        assert all(a.vertex_index==b.vertex_index for a,b in zip(m.loops,src.loops))
        assert all(a.vertices[:]==b.vertices[:] for a,b in zip(m.edges,src.edges))
        flat=np.array([x.uv[:]for x in m.uv_layers.active.data],dtype='d')
        result=inspect(src,flat,seam,ef)
    finally:
        if ctx.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
        bpy.data.objects.remove(temp,do_unlink=True)
        if m.users==0:bpy.data.meshes.remove(m)
        for obj in prior:obj.select_set(True)
        vl.objects.active=old
    uv=src.uv_layers.new(name='Skin54',do_init=False)
    uv.data.foreach_set('uv',np.ascontiguousarray(flat,dtype='f').ravel())
    src.edges.foreach_set('use_seam',np.ascontiguousarray(seam))
    uv.active_render=True;src.update()
    coords=np.array([x.uv[:]for x in uv.data],dtype='d')
    assert np.array_equal(coords,flat)
    return result
