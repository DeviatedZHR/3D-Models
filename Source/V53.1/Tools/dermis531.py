"""Axillary skin slide compensator, driven from elbow elevation."""
import numpy as np
from sleeve12 import frame,mesh,points,spin,lengths
def fit(reference,pose,edges):
    x,y,z=reference.T;u=abs(x)
    def sm(t):
        q=np.clip(t,0.,1.);return q*q*(3.-2.*q)
    fall=sm((u-66.)/31)*sm((198.-u)/39)*sm((z-1174.)/48)*sm((1381.-z)/42)*sm((71.-abs(y))/26)
    ids,ir,ix=np.unique(np.round(np.hstack([reference,pose]),2),axis=0,return_index=True,return_inverse=True)
    ix=ix.ravel();q=pose[ir];cap=fall[ir,None]*30
    i,j=np.unique(np.sort(ix[edges],axis=1),axis=0).T
    l=lengths(reference[ir[i]]-reference[ir[j]])
    select=(l>.001)&(cap[i,0]+cap[j,0]>0)
    i=i[select];j=j[select];l=l[select];v=q[i]-q[j];d=q*0
    for t in range(275):
        vec=v+d[i]-d[j];size=np.maximum(lengths(vec),1.e-7)
        push=vec*np.maximum(1.-np.maximum(1.63*l,2.45)/size,0)[:,None]+(d[i]-d[j])*.008
        delta=np.zeros_like(d);np.add.at(delta,i,push);np.add.at(delta,j,-push)
        d-=.116*delta+.0004*d
        d*=np.minimum(1.,cap/np.maximum(lengths(d),1.e-5)[:,None])
    return d[ix]
def drive(key,host,side,title):
    driver=next(a for a in host.data.shape_keys.animation_data.drivers if (title+' '+side)in a.data_path).driver
    dst=key.driver_add('value').driver;dst.type='SCRIPTED'
    for var in driver.variables:
        v=dst.variables.new();v.type=var.type;v.name=var.name
        a,b=var.targets[0],v.targets[0];b.id=a.id;b.bone_target=a.bone_target;b.transform_type=a.transform_type;b.transform_space=a.transform_space;b.rotation_mode=a.rotation_mode
    dst.expression=driver.expression
def apply1(sc,ob,strength,pose,title):
    o=ob['0972'];m=o.data
    edge=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',edge.ravel())
    frame(sc,1);base=points(mesh(o));frame(sc,pose);pos=points(mesh(o))
    dx=fit(base,pos,edge)*strength
    M=spin(next(a for a in sc.objects if a.type=='ARMATURE'),o)
    iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.00001)@M.transpose((0,2,1))
    d=np.einsum('ijk,ik->ij',iv,dx)
    d*=np.minimum(1.,59./np.maximum(lengths(d),.0001))[:,None]
    frame(sc,0);arr=np.empty_like(base,dtype='f');m.shape_keys.key_blocks[0].data.foreach_get('co',arr.ravel())
    for side,sign in [('L',1),('R',-1)]:
        key=o.shape_key_add(name='V531 · 滑移'+title+' '+side,from_mix=False)
        x=arr.copy();x+=d*.001*(sign*base[:,0]>0)[:,None]
        key.data.foreach_set('co',x.ravel());drive(key,ob['0940'],side,title)
    m.shape_keys.update_tag();m.update();frame(sc,0)
    return dict(peak_mm=float(lengths(dx).max()),moved=int((lengths(dx)>.001).sum()))

def apply(sc,ob,strength=1.):
    return dict(lift=apply1(sc,ob,strength,37,"外展上举"),side=apply1(sc,ob,strength,13,"肩高展臂"))
