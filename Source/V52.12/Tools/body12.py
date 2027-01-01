"""V52.12 • full-body adaptive topology for 0972.
No external mesh replacement. Keep the source of each vertex as an explicit point attribute.
Angles are bone-local, all scalar distances below are millimetres.
"""
import bpy, bmesh
import numpy as np

def _p(v):
    p=np.empty((len(v),3),'f'); v.foreach_get('co',p.ravel())
    return p.astype('d')*1000
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3.-2.*t)
def _set(o,ar,name,bone,p,d,formula):
    key=o.shape_key_add(name='V5212 · '+name,from_mix=False)
    key.data.foreach_set('co',np.asarray((p+d)*.001,'f').ravel())
    driver=key.driver_add('value').driver
    driver.type='SCRIPTED'
    var=driver.variables.new();var.name='bend';var.type='TRANSFORMS'
    t=var.targets[0];t.id=ar;t.bone_target=bone;t.transform_type='ROT_X'
    t.rotation_mode='XYZ';t.transform_space='LOCAL_SPACE'
    driver.expression=formula
    o.data.shape_keys.update_tag();o.data.update()

def _base(o):
    if o.data.shape_keys is None: o.shape_key_add(name='Basis',from_mix=False)
    return _p(o.data.shape_keys.key_blocks[0].data)
def knee(o,ar):
    p=_base(o);x,y,z=p.T
    for s,k in [('L',1.),('R',-1.)]:
        w=smooth(k*x/25.)*np.exp(-((z-554.)/84.)**2)*smooth((y+10.)/63.)
        if not np.any(w>1.e-3):continue
        d=np.zeros_like(p);d[:,1]=-32.*w
        _set(o,ar,'膝后 '+s,'DEF-Knee_1.'+s,p,d,'min(1,max(0,(bend-.65)/1.026))')
def contours(o,ar):
    p=_base(o);x,y,z=p.T
    knee(o,ar)
    for s,k in [('L',1.),('R',-1.)]:
        h=k*x
        w=smooth((h-134)/65.)*np.exp(-(((h-247.)*.68-(z-1189.)*.73)/51.)**2)*smooth((8.-y)/31.)
        d=np.zeros_like(p);d[:,1]=15.*w
        _set(o,ar,'肘窝 '+s,'DEF-Forearm_1.'+s,p,d,'min(1,max(0,(-bend-.60)/1.148))')
        w=smooth((h+32.)/64.)*smooth((186.-h)/40.)*np.exp(-((z-984.)/86.)**2)*smooth((0.-y)/85.)
        d=np.zeros_like(p);d[:,1]=28.*w
        _set(o,ar,'髋折 '+s,'DEF-Thigh_1.'+s,p,d,'min(1,max(0,(-bend-.57)/.946))')

def _cost(pos,faces,lo,hi,allow):
    # a->b, c->d are edges of the fan around a.  Reject rollover,
    # triangles of poor aspect ratio or a large normal displacement.
    adj=np.concatenate([faces,faces[:,[1,2,0]],faces[:,[2,0,1]]],axis=0)
    adj=adj[adj[:,0].argsort(kind='stable')]
    n=len(pos)
    counts=np.bincount(adj[:,0],minlength=n)
    limits=np.cumsum(counts)
    a,b=adj[:,0],adj[:,1]
    valid=allow[a] & allow[b] & (counts[a]>=4) & (counts[b]<=9)
    a,b=a[valid],b[valid]
    edge=np.linalg.norm(pos[a]-pos[b],axis=1)
    dist=edge/lo[a]
    fit=dist<=1.01
    a,b,dist=a[fit],b[fit],dist[fit]
    if not len(a): return np.empty((0,2),np.int32)
    cts=counts[a]
    row=np.repeat(np.arange(len(a)),cts)
    ids=np.arange(len(row))+np.repeat(limits[a]-np.cumsum(cts),cts)
    _,c,d=adj[ids].T
    ia=a[row];ib=b[row]
    keep=(c!=ib)&(d!=ib)
    ia,ib,c,d,row=[x[keep] for x in (ia,ib,c,d,row)]
    offsets=np.cumsum(cts-2)-(cts-2)
    def lensq(v):return np.einsum('ij,ij->i',v,v)
    def dot(u,v):return np.einsum('ij,ij->i',u,v)
    r=pos[c]-pos[d];t=pos[ia]-pos[d];u=pos[ib]-pos[d]
    no=np.cross(r,t);ns=np.cross(r,u)
    n2=lensq(no);s2=lensq(ns)
    norm=np.abs(dot(no,u))/np.sqrt(np.maximum(n2,1.e-18))
    roll=dot(no,ns)/np.sqrt(np.maximum(s2*n2,1.e-24))
    aspect=3.4641016*np.sqrt(s2)/np.maximum(lensq(r)+lensq(u)+lensq(r-u),1.e-12)
    # bounded vertex valence, curvature, aspect ratio and silhouette error
    error=np.maximum.reduceat(norm,offsets)/hi[a]
    best=np.minimum.reduceat(aspect,offsets)
    valid=(error<1)&(np.minimum.reduceat(roll,offsets)>.78)&(best>.36)&(counts[a]+counts[b]<=13)
    score=(.4*dist+.52*error-.68*best+.05*np.abs(counts[a]+counts[b]-10))[valid]
    pairs=np.column_stack((a[valid],b[valid]))[score.argsort(kind='stable')]
    choices=[]
    skip=np.zeros(n,bool)
    edgeSets={}
    def ring(i):
        if i not in edgeSets:
            edgeSets[i]=set(adj[limits[i]-counts[i]:limits[i],1])
        return edgeSets[i]
    for a,b in pairs:
        if skip[a] or skip[b]: continue
        if len(ring(a)&ring(b))!=2:continue
        choices.append((a,b))
        skip[list(ring(a)|ring(b))]=True
    return np.asarray(choices,dtype='i').reshape(-1,2)

def adaptive(bm,pos):
    f=np.array([[v.index for v in face.verts]for face in bm.faces],dtype='i')
    assert f.shape[1]==3
    x,y,z=pos.T
    h=np.abs(x)
    hand=(h>399)&(z>810)&(z<1070)
    arm=(h>157)&(z>960)&(z<1314)&~hand
    trunk=(h<144)&(z>933)&(z<1395)
    foot=(z<87)
    allow=hand|arm|foot|trunk
    # Areas covered by the collar and joint lines use a smaller error budget.
    hi=np.select([hand,arm,trunk,foot],[.62,.74,.61,.55],default=.5)
    lo=np.select([hand,arm,trunk,foot],[3.5,7.1,8.8,5.6],default=5.)
    dst=np.arange(len(pos))
    keep=np.ones(len(pos),bool)
    count=[]
    for step in range(10):
        if np.sum(hand&keep)<4000:allow&=~hand
        res=_cost(pos,f,lo,hi,allow&keep)
        if len(res)<12:break
        a,b=res.T
        swap=np.arange(len(pos));swap[a]=b
        dst=swap[dst]
        keep[a]=False
        f=swap[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]
        count.append(len(res))
    bm.verts.ensure_lookup_table()
    targets={bm.verts[i]:bm.verts[dst[i]]for i in np.flatnonzero(~keep)}
    for s in (1,-1):
        starts=np.flatnonzero((x*s>0)&(abs(z-885.2)<.10))
        assert len(starts)==40 and np.all(np.diff(starts)==1)
        for i in range(1,43):
            ring=starts+40*i
            assert np.ptp(z[ring])<1. and np.all(x[ring]*s>0.)
            for j in range(0,40,4):
                l,m,r=[bm.verts[int(k)]for k in ring[j+1:j+4]]
                # 40 to 30 regularly spaced samples, interpolate across each stack.
                l.co=l.co.lerp(m.co,1./3.)
                r.co=r.co.lerp(m.co,1./3.)
                l.copy_from_vert_interp((l,m),1./3.)
                r.copy_from_vert_interp((r,m),1./3.)
                targets[m]=l
    bmesh.ops.weld_verts(bm,targetmap=targets)
    return {'passes':count,'collapsed':len(targets),'leg_loops':[42,40,30]}

def apply(sc,ob):
    o=ob['0972'];m=o.data
    ar=next(x for x in sc.objects if x.type=='ARMATURE')
    audit={'vertices_before':len(m.vertices),'triangles_before':len(m.loop_triangles)}
    p=_base(o)
    bm=bmesh.new()
    bm.from_mesh(m)
    layer=bm.verts.layers.int.new('v5212_source0972')
    for v in bm.verts:v[layer]=v.index
    audit.update(adaptive(bm,p))
    bm.normal_update()
    bmesh.ops.join_triangles(bm,faces=list(bm.faces),cmp_uvs=True,cmp_seam=True,cmp_materials=True,angle_face_threshold=.36,angle_shape_threshold=.74)
    bm.normal_update()
    assert not any(not e.is_manifold for e in bm.edges)
    assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2
    audit.update(vertices_after=len(bm.verts),quad_faces=sum(len(f.verts)==4 for f in bm.faces),tri_faces=sum(len(f.verts)==3 for f in bm.faces))
    bm.to_mesh(m);bm.free();m.update()
    contours(o,ar)
    audit['triangles_after']=len(m.loop_triangles)
    return audit

def palm(sc,ob):
    ar=next(x for x in sc.objects if x.type=='ARMATURE')
    o=ob['0940'];p=_base(o);x,y,z=p.T
    info={}
    for side,sign,delta in [('L',1,(-16.,18.,-9.)),('R',-1,(4.,2.,0.))]:
        w=smooth((sign*x-78.)/91.)*smooth((-y-39.)/57.)*smooth((1003.-z)/111.)
        d=w[:,None]*np.asarray(delta)
        _set(o,ar,'外侧摆让位 '+side,'DEF-Thigh_1.'+side,p,d,'min(1,max(0,(-bend-.86)/.48))')
        info[side]=dict(affected=int(np.sum(w>.0001)),adjust_mm=delta)
    return info
