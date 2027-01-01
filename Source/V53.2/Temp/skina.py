"""Pose-space shoulder skin relief during forward reach. No animation, garment or bind edits."""
import numpy as np
from sleeve12 import frame, mesh, points, spin, lengths

def correction(base, pose, edges):
    # Maintain connected seams and enforce a tensile budget on both triangulations of each quad.
    _,orig,inv=np.unique(np.round(np.hstack([base,pose]),2),axis=0,return_index=True,return_inverse=True)
    inv=inv.ravel()
    x,y,z=base[orig].T;u=abs(x)
    def sm(t):
        t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
    mask=sm((u-66)/28)*sm((208-u)/36)*sm((z-1170.)/54)*sm((1385-z)/40)*sm((80-abs(y))/25)
    i,j=np.unique(np.sort(inv[edges],axis=1),axis=0).T
    sel=(i!=j)&(mask[i]+mask[j]>0)
    verts,local=np.unique(np.stack([i[sel],j[sel]]),return_inverse=True)
    i,j=local.reshape(2,-1)
    key=orig[verts];cap=mask[verts,None]*12.
    goal=np.maximum(1.68*lengths(base[key[i]]-base[key[j]]),2.45)
    v=pose[key[i]]-pose[key[j]];d=np.zeros((len(key),3))
    for _ in range(320):
        delta=d[i]-d[j]
        vec=v+delta; size=np.maximum(lengths(vec),1e-7)
        push=vec*(np.maximum(1.-goal/size,0.)+.15*np.maximum(1.-.725*goal/size,0.))[:,None]+delta*.009
        step=np.zeros_like(d);np.add.at(step,i,push);np.add.at(step,j,-push)
        d-=.078*step+.00035*d
        d*=np.minimum(1.,cap/np.maximum(lengths(d),1.e-5)[:,None])
    out=np.zeros((len(orig),3));out[verts]=d
    return out[inv]

def apply(sc,ob):
    f0=sc.frame_current
    o=ob['0972'];m=o.data
    arm=next(a for a in sc.objects if a.type=='ARMATURE')
    e=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',e.ravel())
    q=np.array([p.vertices[:] for p in m.polygons if len(p.vertices)==4],dtype='i').reshape(-1,4)
    edges=np.vstack([e,q[:,[0,2]],q[:,[1,3]]])
    frame(sc,1);base=points(mesh(o))
    frame(sc,130);pose=points(mesh(o))
    dx=correction(base,pose,edges)
    A=spin(arm,o);T=A.transpose(0,2,1)
    d=np.linalg.solve(T@A+1.e-5*np.eye(3),T@dx[:,:,None])[:,:,0]
    d*=np.minimum(1.,18./np.maximum(lengths(d),.0001))[:,None]
    arr=np.empty_like(base,dtype='f');m.shape_keys.key_blocks[0].data.foreach_get('co',arr.ravel())
    frame(sc,0)
    for side,sign in [('L',1),('R',-1)]:
        key=o.shape_key_add(name='V532 · 肩背前伸滑移 '+side,from_mix=False)
        x=arr.copy();x+=(sign*base[:,0]>0)[:,None]*d*.001
        key.data.foreach_set('co',x.ravel())
        driver=key.driver_add('value').driver;driver.type='SCRIPTED'
        for name,bone in [('s','UpperArm_1'),('e','Forearm_1')]:
            v=driver.variables.new();v.type='TRANSFORMS';v.name=name
            a=v.targets[0];a.id=arm;a.bone_target='DEF-'+bone+'.'+side
            a.transform_type='LOC_Y';a.transform_space='WORLD_SPACE'
        driver.expression='smoothstep(0.090,0.159,s-e)'
    m.shape_keys.update_tag();m.update();frame(sc,f0)
    return dict(peak_mm=float(lengths(dx).max()),moved=int((lengths(dx)>.001).sum()),forward_mm=[90,159],pose=130)

