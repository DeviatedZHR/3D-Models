def apply(sc,ob):
    import sleeve12 as sl
    import numpy as np
    from mathutils import Vector
    sl.frame(sc,120)
    o=ob['0938']; m=o.data
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    k=next(k for k in m.shape_keys.key_blocks if '肘窝' in k.name)
    p=sl.points(sl.mesh(o))
    r=np.linalg.inv(sl.spin(arm,o))
    for a,b in [(467,468),(465,466)]:
        d=(p[b]-p[a])*.093
        k.data[a].co+=Vector(r[a]@d*.001)
        k.data[b].co-=Vector(r[b]@d*.001)
    m.shape_keys.update_tag();m.update()
    sl.frame(sc,0)

