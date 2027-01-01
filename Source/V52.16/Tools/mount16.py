"""V52.16 / cuff mounting. Keep the original topology and rigid forearm binding.
The right sleeve's band and two stars are three independent rigid pieces.
Measurements in the B3 right forearm's rest frame, in millimetres.
"""
import numpy as np

def apply(sc,ob):
    o=ob['0956'];m=o.data;sk=m.shape_keys
    assert len(m.vertices)==1066 and sk and sk.use_relative
    # Use the existing rigid forearm joint. The local axis is expressed in mesh space.
    bone=o.parent.data.bones['V36-Rigid-Forearm_2.R']
    pivot=np.array(bone.head_local,dtype='d')*1000
    axis=np.array([-.675,-.0347,-.737],dtype='d');axis/=np.linalg.norm(axis)
    assert np.linalg.norm(pivot-[-330.04954,5.43416,1098.82426])<.02
    side=np.cross(axis,[0.,-1.,0.]);side/=np.linalg.norm(side)
    front=np.cross(axis,side)
    def normal(points):
        d=points-pivot;d=d-np.outer(d@axis,axis)
        return d/np.linalg.norm(d,axis=1)[:,None]
    def read(vec):
        q=np.empty((len(vec),3),dtype=np.float32)
        vec.foreach_get('co',q.ravel())
        return q.astype('d')*1000
    def put(vec,p):
        vec.foreach_set('co',np.ascontiguousarray(p*.001,dtype='f').ravel())
    old=read(sk.key_blocks[0].data)
    i=np.arange(len(old))
    groups=[(i<238)|(i>=695),(i>=238)&(i<471),(i>=471)&(i<695)]
    # One continuous angular section across UV splits. Keep the curved band
    # clear of the cloth on the forward return and at the rear fold.
    delta=old-pivot
    angle=np.degrees(np.arctan2(delta@front,delta@side))
    rise=np.interp(angle,
        [-110,-102,-95,-90,-80,-70,-60,-50,-40,-30,-10,0,13,22,30,40,48,56,63,72,80,90],
        [20.,18.8,16.8,14.,8.9,3.6,2.9,3.,2.7,2.5,3.4,5.4,6.6,8.6,8.6,7.6,6.8,5.2,4.,2.2,2.3,2.2])
    shift=normal(old)*rise[:,None]
    for subset,pad in zip(groups[1:],(2.04,2.16)):
        shift[subset]=pad*normal(old[subset].mean(0,keepdims=True))[0]
    p=old+shift
    # Calibrate cuff clearance at the three existing rest / relax / free
    # cuff states. Only translation per unit, no bent star tips on a pose blend.
    relax=np.zeros_like(p);loose=np.zeros_like(p)
    pads=[normal(p[[845]])[0]]+[normal(p[g].mean(0,keepdims=True))[0]for g in groups[1:]]
    for g,n,offset,end in zip(groups,pads,(-.76,-.75,-3.25),(0.,-.50,-.78)):
        relax[g]=n*offset;loose[g]=n*(end-offset)
    assert 'V523_RelaxFit' in sk.key_blocks and 'V5213 · 袖内缘松量 R' in sk.key_blocks
    for key in list(sk.key_blocks)[1:]:
        assert key.relative_key==sk.key_blocks[0]
        if key.name=='V523_RelaxFit':q=p+relax
        elif key.name=='V5213 · 袖内缘松量 R':q=p+loose
        else:
            # Preserve the average seating motion of old fit targets, removing
            # any internal stretch within each separate metal ornament.
            diff=read(key.data)-old;q=p.copy()
            for g in groups:q[g]+=diff[g].mean(0)
        put(key.data,q)
    put(sk.key_blocks[0].data,p);put(m.vertices,p)
    sk.update_tag();m.update();o.update_tag()
    return dict(part='0956',joint=bone.name,cuff='0942',sleeve='0939',
        pieces=['band','rear star','front star'],seats=[845,315,523],
        rigid_vertex_counts=[int(g.sum())for g in groups],
        displacement_max_mm=round(float(np.linalg.norm(shift,axis=1).max()),4),
        displacement_mean_mm=round(float(np.linalg.norm(shift,axis=1).mean()),4))

def apply_left(sc,ob):
    """Mount both left stars on the existing 0941 rolling hem.
    Cuff blend amounts transfer to rigid, independent translations."""
    o=ob['0955'];m=o.data;sk=m.shape_keys
    assert len(m.vertices)==453 and sk and sk.use_relative
    bone=o.parent.data.bones['V36-Rigid-Forearm_2.L']
    pivot=np.array(bone.head_local,dtype='d')*1000
    assert np.linalg.norm(pivot-[330.04954,5.43484,1098.82402])<.02
    axis=np.array([.675,-.0347,-.737],dtype='d');axis/=np.linalg.norm(axis)
    def read(vec):
        q=np.empty((len(vec),3),dtype=np.float32)
        vec.foreach_get('co',q.ravel())
        return q.astype('d')*1000
    def put(vec,p):
        vec.foreach_set('co',np.ascontiguousarray(p*.001,dtype='f').ravel())
    p=read(sk.key_blocks[0].data)
    groups=[np.arange(len(p))<229,np.arange(len(p))>=229]
    shift=np.zeros_like(p);relax=shift.copy();loose=shift.copy()
    for g,pad,dr,dl in zip(groups,(2.20,2.15),(-2.90,-.62),(2.31,.22)):
        n=p[g].mean(0)-pivot;n-=np.dot(n,axis)*axis;n/=np.linalg.norm(n)
        shift[g]=n*pad;relax[g]=n*dr;loose[g]=n*dl
    for key in list(sk.key_blocks)[1:]:
        assert key.relative_key==sk.key_blocks[0]
        diff=read(key.data)-p
        q=p+shift
        for g in groups:q[g]+=diff[g].mean(0)
        put(key.data,q)
    put(sk.key_blocks[0].data,p+shift);put(m.vertices,p+shift)
    for name,src,d in [('垂臂','V523_RelaxFit',relax),('松量','V5213 · 袖内缘松量 L',loose)]:
        key=o.shape_key_add(name='V5216 · 左袖扣'+name,from_mix=False)
        put(key.data,p+shift+d)
        drv=key.driver_add('value').driver;drv.type='AVERAGE'
        var=drv.variables.new();var.name='cuff';var.type='SINGLE_PROP'
        target=var.targets[0];target.id=ob['0941']
        target.data_path=ob['0941'].data.shape_keys.key_blocks[src].path_from_id('value')
        target.data_path='data.shape_keys.'+target.data_path
        assert target.id.path_resolve(target.data_path) is not None
    sk.update_tag();m.update();o.update_tag()
    return dict(part='0955',joint=bone.name,cuff='0941',sleeve='0938',
        pieces=['front star','rear star'],rigid_vertex_counts=[229,224],
        displacement_max_mm=2.20)

