"""V53.3 leg relief in mm. Mesh-space edits to every relative key, no topology changes.
Smooth transitions follow the observed direction changes on X's exposed left thigh,
patella and calf. R1 hip, knee and ankle axes remain the measurement basis.
"""
import numpy as np

def _ease(x):
    u=np.clip(x,0.,1.)
    return u*u*(3.-2.*u)

def relief(p,fabric=False):
    # Use body-space sampling across the stocking and both of its separate emblems.
    x,y,z=np.asarray(p,dtype='d').T
    dz=np.zeros_like(x)
    mask=_ease((z-121.)/39.)*_ease((771.-z)/79.)
    heights=[115,160,205,245,300,350,390,425,460,485,505,530,550,570,590,620,660,690,720,770]
    ax=np.interp(z,heights,[77,77,78,77,76,75,75,77,80,80,79,74,73.8,74,74,74.6,76,78,80,81.5])
    ay=np.interp(z,heights,[18,21,23,25,30,34,36,36,34,28,24,18,13.5,8,4,0,-4,-7,-9,-10])
    # 0° anterior, positive toward lateral side (mirrored by side).
    angle=np.arctan2(abs(x)-ax,ay-y)
    def g(h,w):return np.exp(-.5*((z-h)/w)**2)
    def a(c,w):return np.exp((np.cos(angle-np.deg2rad(c))-1.)/np.deg2rad(w)**2)
    def bump(h,w,c,b):return g(h,w)*a(c,b)
    # Turn the vastus lateralis surface into the front plane. Its high point is above
    # the medial one. Keep a broad undivided front rather than scoring the thigh.
    thigh=(2.65*bump(660,62,40,30)-1.57*bump(657,55,-52,25)
         +1.53*bump(617,30,-25,21)-1.03*bump(624,37,19,12)
         +.92*bump(667,57,-126,27)-.72*bump(657,67,155,23))
    # Medial and lateral facets, soft patellar cap, tendon and back-of-knee turn.
    knee=(3.42*bump(564,19,1,21)-.82*bump(598,12,3,21)
        -2.97*bump(561,23,-54,19)-2.16*bump(540,19,52,17)
        +1.42*bump(555,18,-92,14)+1.32*bump(546,16,88,18)
        -1.08*bump(541,10,0,17)+1.42*bump(522,15,-5,17)
        -2.18*bump(554,25,140,32)-1.27*bump(548,24,-156,34)
        -1.55*bump(562,13,179,28)+.67*bump(551,21,-115,16))
    # Asymmetric heads of gastrocnemius and shallow diagonal tibial ridge.
    shin=(1.84*bump(406,46,-138,24)+1.18*bump(445,36,141,22)
        -.81*bump(422,42,178,13)-1.37*bump(428,56,49,21)
        +1.18*bump(436,43,84,21)-1.10*bump(496,25,-122,34)
        +1.46*bump(413,91,-6+.061*(z-407),13)
        -.82*bump(407,72,-32+.056*(z-407),12)+.94*bump(395,66,16,16)
        +1.05*bump(340,45,109,25)-.62*bump(326,61,-103,29))
    # Narrow Achilles transition and staggered malleoli, softly expressed through socks.
    ankle=(1.66*bump(167,15,-97,20)+1.58*bump(152,12,96,19)
         -.84*bump(223,37,137,19)-.78*bump(234,39,-138,21)
         +.78*bump(213,39,178,14)+.76*bump(210,44,-6,15))
    scale=.74 if fabric else 1.
    radial=scale*(thigh+knee+shin+ankle)
    # Back of knee originally extended too far rearward. Do not drag the front
    # of the kneecap back with it. Keep more clearance behind the patella.
    mx=1.34*g(648,64)+2.05*g(553,55)+1.73*g(447,61)-.55*g(275,55)
    my=-1.8*g(554,50)*a(180,63)-1.15*g(372,80)*a(0,48)
    # Broaden tibial contour just below the taper, while keeping original boot fit.
    dx=np.sign(x)*(mx+np.sin(angle)*radial+1.05*g(390,57)*np.sin(angle))
    dy=my-np.cos(angle)*radial
    return np.stack((dx,dy,dz),axis=1)*mask[:,None]

def apply(sc,ob):
    result={}
    for tag in ('0972','0959','0960','0965','0966'):
        obj=ob[tag];me=obj.data
        keys=[k.data for k in me.shape_keys.key_blocks] if me.shape_keys else [me.vertices]
        arr=np.empty((len(me.vertices),3),'f')
        keys[0].foreach_get('co',arr.ravel())
        delta=relief(arr.astype('d')*1000.,tag!='0972')
        selected=np.flatnonzero(np.any(delta!=0,axis=1))
        assert len(selected)>0
        for key in keys:
            key.foreach_get('co',arr.ravel())
            arr[selected]+=delta[selected]*.001
            key.foreach_set('co',arr.ravel())
        if me.shape_keys:me.shape_keys.update_tag()
        me.update()
        result[tag]=dict(count=int(len(selected)),peak_mm=round(float(np.linalg.norm(delta,axis=1).max()),4),mean_mm=round(float(np.linalg.norm(delta[selected],axis=1).mean()),4),relative_keys=len(keys))
    result['0966']['knee_fit_mm']=attach_emblem(ob['0966'],ob['0960'])
    return result

def attach_emblem(emblem,sock):
    # The right sock's knee corrector previously moved through its attached star.
    # Interpolate the displacement of the nearest supporting triangle, then fit an
    # affine shift across the emblem to avoid shearing the tips individually.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    from mathutils.geometry import barycentric_transform
    m=sock.data;keys=m.shape_keys
    p=[v.co.copy() for v in keys.key_blocks[0].data];q=[v.co.copy() for v in keys.key_blocks['V5212 · 膝后 R'].data]
    m.calc_loop_triangles();faces=[tuple(t.vertices[:]) for t in m.loop_triangles]
    tree=BVHTree.FromPolygons(p,faces,all_triangles=True)
    points=[v.co.copy() for v in emblem.data.shape_keys.key_blocks[0].data];offset=[]
    for pos in points:
        u,normal,k,dist=tree.find_nearest(pos)
        ix=faces[k];offset.append(barycentric_transform(u,*[p[i] for i in ix],*[q[i] for i in ix])-u)
    a=np.array(points,dtype=float)[:,1:]
    a=np.column_stack([np.ones(len(a)),a-a.mean(0)])
    delta=a@np.linalg.lstsq(a,np.array(offset,dtype=float),rcond=None)[0]
    key=emblem.shape_key_add(name='V533 · 袜饰屈膝跟随 R',from_mix=False)
    for v,base,off in zip(key.data,points,delta):v.co=base+Vector(off)
    source=next(d.driver for d in keys.animation_data.drivers if '膝后 R' in d.data_path)
    drv=key.driver_add('value').driver;drv.type='SCRIPTED'
    var=drv.variables.new();var.name='bend';var.type='TRANSFORMS'
    t=var.targets[0];ref=source.variables[0].targets[0]
    for attr in ['id','bone_target','transform_type','transform_space','rotation_mode']:setattr(t,attr,getattr(ref,attr))
    drv.expression=source.expression
    return round(float(np.linalg.norm(delta,axis=1).max()*1000),4)
