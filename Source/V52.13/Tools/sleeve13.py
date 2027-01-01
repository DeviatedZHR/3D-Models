"""V52.13 • reduce oblique bulk, retain the shoulder joint locations, flared cuff and pin topology."""
import bpy,bmesh,numpy as np
def smooth(x):
    x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def coords(v):
    c=np.empty((len(v),3),'f');v.foreach_get('co',c.ravel());return c.astype(float)*1000.
def length(x):return np.sqrt(np.sum(x*x,axis=-1))
def chart(p,sign):
    n=np.array([139.5,7.7,-151.1]);n/=length(n)
    u=np.cross([0.,-1.,0.],n);u/=length(u)
    v=np.cross(u,n)
    R=np.stack([n,u,v],axis=0)*[sign,1.,1.]
    root=np.array([107.9*sign,2.,1340.2])
    l,x,y=((p-root)@R.T).T
    return l,x,y,R
def panel(o,sign,mag=1.):
    m=o.data;p=coords(m.vertices)
    l,x,y,R=chart(p,sign)
    # Straighten the outer generator between apex, bicep and flared fold.
    a=smooth((l-11.)/42.)*smooth((346.-l)/45.)
    b=smooth((x+10.)/38.)
    c=smooth((l-125.)/137.)
    h=smooth((l-118.)/92.)
    dx=-a*(b*(.114 + .105*c)+(1.-b)*.098*c)*(x-4.)
    dy=-a*(.048+.16*c+.076*smooth((y+7.)/36.)*(1.-c))*(y-4.)
    # Preserve seam anchors and allow a narrow shoulder transition.
    fixed=[v.index for v in m.vertices if m.attributes['pin50_2'].data[v.index].value]
    dist=np.min(length(p[:,None,:]-p[None,fixed,:]),axis=1)
    alpha=smooth((dist-11.)/23.)
    delta=(dx[:,None]*R[1]+dy[:,None]*R[2])*alpha[:,None]*mag
    sk=m.shape_keys.key_blocks
    for k in sk:
        key=coords(k.data)
        if k.name=='V523_RelaxFit':
            key=p+(key-p)*(1.-.60*smooth((l-175)/60))[:,None]
        if '双肩前伸' in k.name:
            key-=delta*smooth((-y-8.)/19.)[:,None]*smooth((163.-l)/36.)[:,None]
            key-=R[2]*((smooth((-y-15.)/13.)*smooth((103.-abs(l-114.))/63.)*smooth((52.-abs(x))/23.)*alpha)*3.7)[:,None]
        if k.name.startswith('V5212') and '肘窝' in k.name:
            key-=delta*smooth((145.-abs(l-205.))/60.)[:,None]
        key+=delta
        k.data.foreach_set('co',np.asarray(key*.001,'f').ravel())
    m.vertices.foreach_set('co',np.asarray((p+delta)*.001,'f').ravel())
    m.shape_keys.update_tag();m.update()
    return dict(peak_mm=float(length(delta).max()),anchors=len(fixed))
def refine(o,sign,limit=270):
    m=o.data;V=len(m.vertices);p=coords(m.vertices)
    old={k.name:coords(k.data) for k in m.shape_keys.key_blocks}
    bm=bmesh.new();bm.from_mesh(m);bm.normal_update();bm.verts.index_update()
    l,x,y,R=chart(p,sign)
    roots=[a.value for a in m.attributes['pin50_2'].data]
    allowed= (l>86.) & (l<338.) & (np.abs(p[:,0])>=201)
    allowed&=~((np.abs(l-205.)<62.)&(y<0.))
    def eligible(e):
        if not e.is_manifold or e.seam or not e.smooth:return False
        if any(roots[v.index] or not allowed[v.index] or v.is_boundary for v in e.verts):return False
        return True
    es=sorted([e for e in bm.edges if eligible(e)],key=lambda e:-e.calc_length())[:limit]
    # Parametrize prospective edge midpoints before the split.
    ids=np.array([[v.index for v in e.verts] for e in es],dtype=int)
    mid=p[ids].mean(1)
    bmesh.ops.subdivide_edges(bm,edges=es,cuts=1,use_grid_fill=False,use_only_quads=False,use_single_edge=False,smooth=0.)
    bm.normal_update()
    fs=[f for f in bm.faces if len(f.verts)>4]
    if fs:bmesh.ops.triangulate(bm,faces=fs)
    bm.verts.index_update()
    fs=[f for f in bm.faces if len(f.verts)==3 and any(i.index>=V for i in f.verts)]
    bmesh.ops.join_triangles(bm,faces=fs,cmp_uvs=True,cmp_seam=True,cmp_sharp=True,cmp_materials=True,angle_face_threshold=.30,angle_shape_threshold=.81)
    # A midpoint and both ends of its parent edge in a single quad make a
    # collinear corner. Lock its opposite diagonal before pose triangulation.
    bm.verts.index_update()
    vv=sorted((v for v in bm.verts if v.index>=V),key=lambda v:v.index)
    centers=np.array([list(v.co) for v in vv])*1000.
    par={i.index:set(ids[j].tolist()) for i,j in zip(vv,length(centers[:,None,:]-mid[None,:,:]).argmin(1))}
    split=[]
    for f in list(bm.faces):
        if len(f.verts)!=4:continue
        vs=list(f.verts);numbers={v.index for v in vs}
        for idx,v in enumerate(vs):
            if v.index in par and par[v.index]<=numbers:
                target=vs[(idx+2)%4];assert target.index not in par[v.index]
                split.append([v.index,target.index])
                bmesh.utils.face_split(f,v,target)
                break
    bm.normal_update()
    bm.to_mesh(m);bm.free();m.update()
    for k in m.shape_keys.key_blocks:
        q=coords(k.data)
        assert np.max(abs(q[:V]-old[k.name]))<.0002,(o.name,k.name,np.max(abs(q[:V]-old[k.name])))
    assert np.max(abs(coords(m.vertices)[:V]-p))<.0002
    new=coords(m.vertices)[V:];dist=length(new[:,None,:]-mid[None,:,:]);nearest=dist.argmin(1)
    assert dist.min(1).max()<.0003
    origin=ids[nearest]
    for i in range(V,len(m.vertices)):
        m.attributes['c44'].data[i].value=0
        m.attributes['pin50_2'].data[i].value=0
    m.update()
    return dict(locked_diagonals=split,midpoint_edges=origin.tolist(),before=V,after=len(m.vertices),quads=sum(len(f.vertices)==4 for f in m.polygons))
def soften(sc,ob,report):
    import sleeve12 as sl
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    for frame,mode,fac in [(120,'肘窝',.58),(37,'上举',.18),(13,'肩高',.12)]:
        sl.frame(sc,frame)
        for n,sg in [('0938',1),('0939',-1)]:
            if (frame==37 and sg<0) or (frame==13 and sg>0):continue
            o=ob[n];m=o.data;rest=coords(m.vertices)
            p=sl.points(sl.mesh(o))
            idx=np.unique(np.round(rest,2),axis=0,return_inverse=True)[1].ravel()
            e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
            ii,jj=np.unique(np.sort(idx[e],axis=1),axis=0).T
            lines=len(np.unique(idx));dd=np.bincount(np.r_[ii,jj],minlength=lines)
            l,x,y,R=chart(rest,sg)
            if frame==13:w=smooth((30.-abs(l-60.))/20.)*smooth((-x-16.)/10)*smooth((y-14.)/21.)
            if frame==37:w=smooth((115.-abs(l-143.))/36.)*smooth((x-6.)/17.)*smooth((24.-y)/15.)
            if frame==120:w=np.maximum(smooth((80.-abs(l-205.))/34.)*smooth((9.-y)/24.),smooth((36.-abs(l-90.))/13.)*smooth((-x-8.)/16.))
            h=np.zeros((lines,3));h[idx]=p
            d=h[jj]-h[ii]
            res=np.stack([np.bincount(ii,g,minlength=lines)-np.bincount(jj,g,minlength=lines)for g in d.T],1)/np.maximum(1.,dd[:,None])
            dx=res[idx]*w[:,None]*fac
            M=sl.spin(arm,o);iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.001)@M.transpose((0,2,1))
            delta=np.einsum('ijk,ik->ij',iv,dx)
            k=next(k for k in m.shape_keys.key_blocks if mode in k.name and 'V5212' in k.name)
            k.data.foreach_set('co',np.ascontiguousarray((coords(k.data)+delta)*.001,dtype='f').ravel())
            m.shape_keys.update_tag();m.update()
            report[n][mode]=float(length(delta).max())
    sl.frame(sc,0)
def apply(sc,ob):
    for n,sign in [('0941',1),('0942',-1),('0935',1),('0936',-1),('0955',1),('0956',-1)]:
        m=ob[n].data;key=m.shape_keys.key_blocks.get('V523_RelaxFit')
        if key:
            p=coords(m.vertices)
            key.data.foreach_set('co',np.asarray((p+.4*(coords(key.data)-p))*.001,'f').ravel())
            m.shape_keys.update_tag();m.update()
    result={}
    for n,sign in [('0938',1),('0939',-1)]:
        o=ob[n];result[n]=panel(o,sign);result[n].update(refine(o,sign))
    soften(sc,ob,result)
    # Begin releasing the inner elbow earlier as the wrist rises. Keep the
    # fully flexed target and the 78 mm endpoint of the previous driver.
    for n in ['0938','0939']:
        m=ob[n].data
        for d in m.shape_keys.animation_data.drivers:
            if '肘窝' in d.data_path:
                d.driver.expression=d.driver.expression.replace('(wZ-eZ-0.027)/0.051','(wZ-eZ+0.044)/0.122')
        m.shape_keys.update_tag()
    return result
