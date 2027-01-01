"""Restore the three original H0 prints from their PMX atlas without moving H2 silk.
Projection uses undeformed front-facing coordinates in mm. All three patterns remain
linked to the H0 embedded image. No external image or redraw is required.
"""
import numpy as np

def source_map(me,x,z):
    me.calc_loop_triangles()
    xyz=np.array([v.co[:] for v in me.vertices])[np.array([t.vertices[:] for t in me.loop_triangles])]*1000
    uvs=np.array([v.uv[:] for v in me.uv_layers['PMX_UV'].data])[np.array([t.loops[:] for t in me.loop_triangles])]
    uv=np.zeros((len(x),2)); depth=np.full(len(x),-np.inf)
    for (a,b,c),tri in zip(xyz,uvs):
        h=b-a;j=c-a;k=h[0]*j[2]-h[2]*j[0]
        if abs(k)<1.e-9:continue
        i=((x-a[0])*j[2]-(z-a[2])*j[0])/k
        l=(-(x-a[0])*h[2]+(z-a[2])*h[0])/k
        f=-(a[1]+i*h[1]+l*j[1])
        use=(i>=-1e-6)&(l>=-1e-6)&(i+l<=1.000001)&(f>depth)
        if use.any():
            depth[use]=f[use]
            uv[use]=tri[0]+i[use,None]*(tri[1]-tri[0])+l[use,None]*(tri[2]-tri[0])
    valid=np.isfinite(depth)
    assert valid.any()
    if not valid.all():
        ids=np.where(valid)[0]
        for i in np.where(~valid)[0]:
            uv[i]=uv[ids[np.argmin((x[i]-x[ids])**2+(z[i]-z[ids])**2)]]
    return uv,valid

def restore(ob,original):
    """Call on a single-user H2T3 ribbon mesh before rest-position shape changes."""
    me=ob.data
    n=original['id523']
    assert n in ('0948','0949','0950') and 'H0_Atlas' not in me.uv_layers
    blue=n=='0950'
    x,y,z=np.array([v.co[:] for v in me.vertices]).T*1000
    # H0 projected mark centers, from the rest pose at 445 mm / 1080 pixels.
    sx,sy={'0948':(435,471),'0949':(317,448),'0950':(606,734)}[n]
    cx=8+(sx-432)*445/1080
    cz=1237-(sy-540)*445/1080
    def gate(x,l,h,feather=2.8):
        return np.clip(np.minimum(x-l,h-x)/feather,0.,1.)
    if blue:
        # Same reading direction as H0. Center the taper on the wider new return.
        u=(x-105)*.847+(z-1154)*.531+3
        v=(x-105)*.531-(z-1154)*.847
        opacity=gate(u,-11,16)*gate(v,-34,34)
        u=np.clip(u,-11,16);v=np.clip(v,-34,34)
        xx=cx+u*.88+v*.47;zz=cz+u*.47-v*.88
    else:
        left=n=='0949'
        v=(1263 if left else 1257)-z
        u=x-(-23 if left else 22)+(.06 if left else -.065)*v
        low,high=(-14.,15.) if left else (-13.,17.)
        opacity=gate(u,low,high)*gate(v,-19,20)
        xx=cx+np.clip(u,low,high);zz=cz-np.clip(v,-19,20)
    uv,valid=source_map(original.data,xx,zz)
    opacity*=valid
    ids=np.asarray([v.vertex_index for v in me.loops])
    layer=me.uv_layers.new(name='H0_Atlas')
    layer.data.foreach_set('uv',uv[ids].astype('f').ravel())
    me.uv_layers.active=layer;layer.active_render=True
    mask=me.attributes.new('H0_Mask','FLOAT','POINT')
    mask.data.foreach_set('value',opacity.astype('f'))
    old=original.data.materials[0].node_tree
    atlas=next(n.image for n in old.nodes if n.type=='TEX_IMAGE')
    m=me.materials[0].copy();me.materials[0]=m
    m.name='525 · H0 / '+n+('  原版横纹' if blue else '  原版白带纹样')
    tree=m.node_tree;link=tree.links.new
    def node(t,x,y,label):
        i=tree.nodes.new('ShaderNode'+t);i.label=label;i.location=(x,y);return i
    ink=next(i for i in tree.nodes if i.type=='TEX_IMAGE')
    ink.label='H0 原始图集';ink.image=atlas;ink.interpolation='Linear';ink.location=(-1840,-60)
    uvmap=node('UVMap',-2040,-60,'原版图集坐标');uvmap.uv_map='H0_Atlas'
    link(uvmap.outputs[0],ink.inputs[0])
    ma=next(i for i in tree.nodes if i.label=='蓝墨印花')
    cut=node('Attribute',-1280,-445,'印花边界');cut.attribute_name='H0_Mask'
    hsv=node('SeparateColor',-1560,-80,'原图 · 饱和度');hsv.mode='HSV';link(ink.outputs[0],hsv.inputs[0])
    sel=node('MapRange',-1290,-100,'印花选择')
    sel.interpolation_type='SMOOTHSTEP';sel.clamp=True
    sel.inputs[1].default_value=.165 if blue else .132
    sel.inputs[2].default_value=.47 if blue else .43
    link(hsv.outputs[1],sel.inputs[0])
    mul=node('Math',-995,-185,'仅提取原版印纹');mul.operation='MULTIPLY'
    link(sel.outputs[0],mul.inputs[0]);link(cut.outputs['Fac'],mul.inputs[1]);link(mul.outputs[0],ma.inputs[0])
    if not blue:
        orig=next(i for i in old.nodes if i.type=='HUE_SAT')
        hue=node('HueSaturation',-985,150,'H0 岩蓝纹饰')
        for i in range(3):hue.inputs[i].default_value=orig.inputs[i].default_value
        link(sel.outputs[0],hue.inputs[3]);link(ink.outputs[0],hue.inputs[4]);link(hue.outputs[0],ma.inputs[2])
    else:
        tone=node('HueSaturation',-985,150,'蓝缎底色补偿');tone.inputs[1].default_value=1.16;tone.inputs[2].default_value=.87
        link(ink.outputs[0],tone.inputs[4]);link(tone.outputs[0],ma.inputs[2])
    me.update()
    return m

