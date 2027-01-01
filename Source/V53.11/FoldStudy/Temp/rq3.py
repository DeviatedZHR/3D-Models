"""Seat study. Shape samples from fit pose inform the spatial correction.
The runtime deformation is a smooth function of two hip rotations.
"""
import numpy as np
import bpy
from base5311 import activate,indexed
from cloth538 import attr

def smooth(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)

def pull(p,lab):
    x,y,z=p.T
    ax=abs(x)
    if lab=="Dress":
        curve=np.array([(-120,26),(-108,27),(-92,21),(-70,15),(-50,12),(-25,12),(0,15),(20,18),(40,21),(60,30),(80,33),(100,34),(120,20),(140,10),(160,4.5),(185,1),(204,0)])
        d=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,202,101)*smooth(y,-65,-2)
        d*=1.-(1.-smooth(x,-125,36))*(1.-smooth(z,0,70))
        d*=smooth(x,-118,-48)
        a=smooth(x,114,145)*smooth(x,190,165)*smooth(z,0,28)*smooth(z,76,51)
        d+=a*(9.-.24*(x-155)+.181*(z-36)-d)
    elif lab in ("0940","0953"):
        curve=np.array([(-120,62),(-105,60),(-90,52),(-70,46),(-45,39),(-20,31),(0,28),(20,26),(40,33),(60,40),(80,44),(100,49),(120,46),(140,39),(160,28),(180,13),(205,5),(237,0)])
        d=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,220,113)*smooth(y,-65,12)
        d*=1.-(1.-smooth(x,-94,46))*(1.-smooth(z,0,70))
        d*=smooth(x,-112,-48)
        d*=1.-.35*smooth(z,63,100)*smooth(x,79,19)
        a=smooth(x,-3,-37)*smooth(x,-192,-140)*smooth(z,-20,14)*smooth(z,94,58)*smooth(y,82,114)
        d+=a*(.19*(x+145)+.055*(z-28)-d)
    if lab in ('Dress','0940','0953'):
        scale = smooth(x,5,-65)
        if lab=='Dress':
            curve=np.array([(-120,11),(-90,11),(-70,9),(-50,7),(-25,8),(0,12),(20,16),(40,20),(60,25),(80,30),(100,35),(120,22),(140,10),(160,4.5),(185,1),(204,0)])
            candidate=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,188,103)*smooth(y,-65,-2)
        else:
            curve=np.array([(-120,15),(-95,17),(-75,19),(-55,22),(-35,26),(-15,23),(5,23),(30,27),(55,33),(75,40),(100,43),(120,44),(140,36),(160,25),(180,13),(205,5),(237,0)])
            candidate=np.interp(z,curve[:,0],curve[:,1])*smooth(ax,195,124)*smooth(y,-65,12)
        d+=scale*(candidate-d)
    elif lab in anchors:
        d=(20+smooth(z,165,130)*9)*smooth(y,13,62)
        if lab in ("0610","0727"):d*=.14
        if lab in ("0611","0728"):d*=.5
    else:
        d=28*smooth(np.sqrt((ax-95)**2+(y-65)**2+(z-136)**2),295,50)
    if lab=='0610':d*=0;d-=13.
    if lab=='0727':d*=0;d-=3.
    if lab in ('Dress','0940'):
        from pathlib import Path
        src=np.load(Path(__file__).resolve().parent/'rearrear1orig.npz')[lab+'v']
        delta=np.load(Path(__file__).resolve().parent/'rqopt.npz')[lab]
        for i in np.flatnonzero(abs(delta)>1.e-5):
            j=np.argmin(np.linalg.norm(p-src[i],axis=1))
            d[j]-=delta[i]
    if lab=='Dress':
        blend=smooth(x,-198,-165)*smooth(x,-105,-135)*smooth(z,-71,-34)*smooth(z,29,-3)
        d+=blend*(4.4+.135*(x+150)+.05*(z+15)-d)
    return -d*.001

anchors='0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728'.split()
feathers='0612 0613 0614 0635 0636 0637 0658 0659 0660 0729 0730 0731 0752 0753 0754 0775 0776 0777'.split()
labels=['Dress','0940','0953']+anchors+feathers
def apply(sc,oo,src):
    frame=sc.frame_current
    activate(sc,160)
    dg=bpy.context.evaluated_depsgraph_get()
    c=np.mean([np.array(src.matrix_world@src.pose.bones[side+'足D'].head) for side in ('左','右')],0)*1000
    pos={n:indexed(oo[n],dg)[0]-c for n in labels}
    g=bpy.data.node_groups.new('Y3 · 后幅与羽饰联动','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    def node(ty,x,y):
        no=g.nodes.new(ty);no.location=(200*x,220*y);return no
    link=g.links.new
    a=node('ShaderNodeValue',-4,0);a.label='双髋共同屈曲'
    dr=a.outputs[0].driver_add('default_value').driver
    dr.type='SCRIPTED'
    for name,side in [('l','左'),('r','右')]:
        v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
        for b,t in zip([side+'足D','下半身'],v.targets):t.id=src;t.bone_target=b
    dr.expression='min(l,r)'
    k=node('ShaderNodeMapRange',-3,0);k.interpolation_type='SMOOTHSTEP';k.clamp=True
    link(a.outputs[0],k.inputs[0]);k.inputs[1].default_value=.75;k.inputs[2].default_value=1.38
    pin=node('GeometryNodeInputNamedAttribute',-3,1);pin.data_type='FLOAT';pin.inputs['Name'].default_value='fit_rear5311'
    mul=node('ShaderNodeMath',-2,0);mul.operation='MULTIPLY';link(k.outputs[0],mul.inputs[0]);link(pin.outputs[0],mul.inputs[1])
    off=node('ShaderNodeCombineXYZ',-1,0);link(mul.outputs[0],off.inputs[1])
    setp=node('GeometryNodeSetPosition',0,1);link(off.outputs[0],setp.inputs['Offset'])
    link(node('NodeGroupInput',-1,1).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',1,1).inputs[0])
    for n,pp in pos.items():
        o=oo[n]
        attr(o,'fit_rear5311',pull(pp,n))
        m=o.modifiers.new('Y3 · 后幅与羽饰贴合','NODES');m.node_group=g
        o.update_tag()
    activate(sc,frame)
    bpy.context.view_layer.update()


