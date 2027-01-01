def apply(sc,ob):
    from mathutils import Vector
    m=ob['0939'].data
    x=1112
    a,b,c=[m.vertices[i].co.copy() for i in (422,415,704)]
    e=(a-c).normalized()
    d=(a+c)*.5-b
    u=(d-d.dot(e)*e).normalized()*.00016
    m.vertices[x].co+=u
    for k in m.shape_keys.key_blocks:
        k.data[x].co+=u
    # The two UV splits are coincident. Move both sides of each split together.
    for i in [872,873,876,877]:
        m.vertices[i].co.x+=.00060
        for k in m.shape_keys.key_blocks:
            k.data[i].co.x+=.00060
    m.shape_keys.update_tag();m.update()
    m=ob['0943'].data
    for j,sign in [(116,1),(168,-1)]:
        u=Vector((-.38*sign,.12,-1.2))*.000125
        m.vertices[j].co+=u
        for k in m.shape_keys.key_blocks:
            k.data[j].co+=u
    m.shape_keys.update_tag();m.update()
    return dict(cap_mm=.60,midpoint_mm=.16,sleeve_seam_mm=.16)
