"""V52.15 shoulder silhouette. One continuous rest-space field (mm) for all
sewn panels, embroidery and underlying skin. Preserve morph deltas. The hanging
fittings use a best-fit rigid transform, not the fabric's nonuniform stretch.
"""
from core15 import activate
import numpy as np
from sleeve13 import coords,length,smooth

parts=('0972','Dress','0937','0938','0939','0940','0943','0974','0000','0954','0958')
def field(p,k):
    # No dependence on pose or timeline. A common field also moves split UV edges.
    x,y,z=p.T
    u=np.abs(x)
    a,b=(5.5,6.) if k=='B2' else (8.,9.)
    fall=smooth((1420.-z)/23.)
    crown=smooth((u-33.)/43.)*smooth((120.-u)/37.)
    crown*=smooth((z-1309.)/58.)*smooth((52.-np.abs(y))/28.)*fall
    side=smooth((u-114.)/40.)*smooth((242.-u)/55.)
    side*=smooth((z-1276.)/64.)*smooth((106.-np.abs(y))/47.)*fall
    # Leave the neck, centre front, armpit and lower arm at rest.
    dx=-np.sign(x)*b*side
    # The rear return folds back into the collar over a narrow bias strip.
    # Give its crest 0.7 mm of extra room without moving the cut line.
    relief=np.exp(-((u-141.)/13.)**2-((y-64.5)/8.)**2-((z-1332.)/7.)**2)
    dx*=1.-.108*relief
    dz=a*crown-.32*b*side*smooth((z-1305.)/48.)
    return np.stack([dx,np.zeros_like(dx),dz],1)

def rigid(p,d):
    q=p+d
    a=p.mean(0);b=q.mean(0)
    U,_,Vt=np.linalg.svd((p-a).T@(q-b))
    R=U@Vt
    assert np.linalg.det(R)>.99999
    return (p-a)@R+b-p


def pose_relief(o,p,delta,arm):
    # The upper arm carries the deltoid toward the collar as the clavicle
    # rotates. Release the tailored rest correction locally at high elevation.
    for side,sign in (('L',1.),('R',-1.)):
        v=delta*(p[:,0]*sign>0)[:,None]
        if np.max(length(v))<1.e-6:continue
        key=o.shape_key_add(name='V5215 · 肩峰展臂 '+side,from_mix=False)
        key.data.foreach_set('co',np.ascontiguousarray((p-v)*.001,'f').ravel())
        dr=key.driver_add('value').driver
        dr.type='SCRIPTED'
        for name,bn,ax in [('s','UpperArm_1','Y'),('e','Forearm_1','Y'),('u','UpperArm_1','Z'),('v','Forearm_1','Z')]:
            var=dr.variables.new()
            var.name=name;var.type='TRANSFORMS'
            tar=var.targets[0];tar.id=arm;tar.bone_target='DEF-'+bn+'.'+side
            tar.transform_type='LOC_'+ax;tar.transform_space='WORLD_SPACE'
        dr.expression='min(1,max(0,(v-u+.026)/.095,(s-e-.025)/.078))'
    o.data.shape_keys.update_tag()

def apply(sc,ob,k):
    if k not in ('B2','B3'):return {}
    activate(sc,0)
    report={}
    for n in parts:
        o=ob[n];m=o.data;sk=m.shape_keys
        p=coords(m.vertices);delta=field(p,k)
        if n in ('0954','0958'):delta=rigid(p,delta)
        idx=length(delta)>.000001
        def put(v,pos):
            pos[idx]+=delta[idx]
            v.foreach_set('co',np.ascontiguousarray(pos*.001,'f').ravel())
        if sk:
            for key in sk.key_blocks:put(key.data,coords(key.data))
            sk.update_tag()
        put(m.vertices,p)
        pose_relief(o,p,delta,next(g for g in sc.objects if g.type=='ARMATURE'))
        m.update();o.update_tag()
        report[n]=dict(changed=int(idx.sum()),min_xyz_mm=delta.min(0).round(4).tolist(),max_xyz_mm=delta.max(0).round(4).tolist())
    activate(sc,0)
    return report

