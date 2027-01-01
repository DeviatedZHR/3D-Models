"""V53. Relaxed-arm continuous flank shaping. All distances in mm.
No changes to skin, rig or rest geometry. The paired closure strip moves
with the coat and sleeve outlines. This also covers the left arm held during a wave.
"""
import numpy as np
from sleeve12 import spin,mesh,points,frame
names=('0940','0938','0939','0943')
def sm(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def field(p,tag,strength=1.):
    x,y,z=p.T;u=np.abs(x)
    # A common displacement for both edges of the sewn return.
    u0=np.clip(u-134.,-8,11)
    z=z+u0*(1.02*sm((z-1234)/13)-1.86*sm((1234-z)/14)*sm((z-1170)/22))
    a=np.where(z>=1239.,30.,41.)
    amount=18.*np.exp(-((z-1239.)/a)**2)*sm((z-1159.)/28)*sm((1301.-z)/25)
    local=sm((z-1234.)/11.)*sm((1275.-z)/15.)
    amount+=(15.35-.362*(z-1251.)-amount)*local
    reach=sm((u-94.)/33.)*sm((190.-u)/39.)*sm((91.-np.abs(y))/41.)
    # Ease the return into the rear panel and spread change over its bias.
    reach*=1.-.31*sm((y-14.)/33.)*sm((z-1235.)/21.)
    dx=-np.sign(x)*amount*reach*strength
    return np.column_stack([dx,0.*dx,0.*dx])
def apply(sc,ob,strength=1.):
    frame(sc,171)
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    data={}
    for n in names:
        o=ob[n];sk=o.data.shape_keys
        p=points(mesh(o));d=field(p,n,strength)
        m=np.linalg.norm(d,axis=1)>.0001
        A=spin(rig,o)[m]
        fix=np.einsum('ijk,ik->ij',np.linalg.inv(A),d[m])
        for name in ('V523_RelaxFit','529 · 左臂保留垂放'):
            k=sk.key_blocks.get(name)
            if k is None:continue
            idx=p[m,0]>0 if name.startswith('529') else np.ones(m.sum(),bool)
            ar=np.empty_like(p,dtype='f')
            k.data.foreach_get('co',ar.ravel())
            ar[np.flatnonzero(m)[idx]]+=fix[idx]*.001
            k.data.foreach_set('co',ar.ravel())
        sk.update_tag();o.data.update();o.update_tag()
        data[n]=dict(moved=int(m.sum()),peak_mm=round(float(np.linalg.norm(d,axis=1).max()),3))
    frame(sc,0)
    return data

