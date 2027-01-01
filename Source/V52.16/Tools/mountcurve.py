import numpy as np

def return_hook(sc,ob):
    """Apply after apply(sc,ob). Re-loft 12 cross sections of the front hook
    using its original UV seam ordering. Geometry stays rigid in every key."""
    o=ob['0956'];m=o.data;sk=m.shape_keys
    x=np.empty((len(m.vertices),3),'f')
    sk.key_blocks[0].data.foreach_get('co',x.ravel());p=x.astype('d')*1000
    r=np.array([[32,28,29,30,34,33,31],[40,35,36,37,38,41,39],[43,46,50,54,42,45,44],
      [48,51,55,57,60,49,47],[53,56,58,61,64,63,52],[66,59,77,62,68,67,65],
      [73,71,79,78,69,70,72],[75,80,85,83,84,74,76],[81,88,89,86,94,87,82],
      [93,91,90,96,97,95,92],[101,99,105,102,103,98,100],[107,109,110,106,114,104,108],
      [113,111,116,118,119,115,112],[121,117,124,128,122,123,120]])
    assert abs(p[70,2]-1042.8)<.2 and len(p)==1066
    ctrl=np.array([p[r[0,:6]].mean(0),[-369.,-70.,1063.],[-373.,-74.,1059.],
                   [-381.5,-74.,1057.],[-382.,-73.,1065.],p[r[13,:6]].mean(0)])
    def bez(t):
        c=ctrl.copy()
        for i in range(5):c=c[:-1]*(1-t)+c[1:]*t
        return c[0]
    z=p.copy();a=np.linspace(0,1,200)
    lengths=np.cumsum(np.r_[0,np.linalg.norm(np.diff([bez(g)for g in a],axis=0),axis=1)])
    for i in range(1,13):
        t=np.interp(i/13*lengths[-1],lengths,a)
        ctr=bez(t);T=bez(t+.0001)-bez(t-.0001);T/=np.linalg.norm(T)
        U=np.cross([0.,1.,0.],T);U/=np.linalg.norm(U)
        V=np.cross(T,U)
        ang=np.arange(7)*np.pi/3+.19*t
        rad=3.05 if i>1 else 2.825
        z[r[i]]=ctr+rad*(np.outer(np.cos(ang),U)+np.outer(np.sin(ang),V))
    delta=(z-p)*.001
    for vec in [*(k.data for k in sk.key_blocks),m.vertices]:
        vec.foreach_get('co',x.ravel());x+=delta
        vec.foreach_set('co',x.ravel())
    sk.update_tag();m.update();o.update_tag()
    return dict(part='0956',rings=12,vertices=84,
       max_ring_link_mm=round(float(np.linalg.norm(np.diff(z[r],axis=0),axis=2).max()),4),
       old_ring_link_mm=round(float(np.linalg.norm(np.diff(p[r],axis=0),axis=2).max()),4))

