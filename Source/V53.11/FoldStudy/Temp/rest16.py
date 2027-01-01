"""Standing back panel. Follow the hip profile and leave the lower hem free."""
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
    curve=np.array([(750,69),(780,70),(800,72),(820,73),(840,76),(860,82),(880,95),(900,102),(920,100),(940,97),(960,92),(980,89),(1000,84),(1020,78),(1040,69),(1060,53),(1080,40),(1090,34),(1110,30),(1130,30)])
    cap=np.interp(z,curve[:,0],curve[:,1])
    gain=.62 if lab=='Dress' else .577
    a=y-cap-(3 if lab=='Dress' else 0)
    d=gain*.5*(a+np.sqrt(a*a+408))
    d*=smooth(z,1090,1030)*smooth(y,0,70)*smooth(ax,255,154)
    if lab=='Dress':
        m=smooth(ax,48,77)*smooth(ax,183,142)*smooth(y,2,65)*smooth(z,1090,1035)
        B=.31*(y-87)-.012*(z-960)+1.
        B+=smooth(z,910,800)*28
        d+=m*(B-d)
    if lab in anchors+feathers:
        d*=smooth(z,940,1065)
    return -d*.001

anchors='0001 0002 0003 0004 0005 0006 0007 0008 0610 0611 0727 0728'.split()
feathers='0612 0613 0614 0635 0636 0637 0658 0659 0660 0729 0730 0731 0752 0753 0754 0775 0776 0777'.split()
labels=['Dress','0940','0953']+anchors+feathers
def apply(sc,oo,src):
    global blend
    frame=sc.frame_current
    activate(sc,171)
    dg=bpy.context.evaluated_depsgraph_get()
    c=np.mean([np.array(src.matrix_world@src.pose.bones[side+'足D'].head) for side in ('左','右')],0)*1000
    pos={n:indexed(oo[n],dg)[0] for n in labels}
    g=bpy.data.node_groups.new('站姿 · 后幅与羽饰联动','GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    def node(ty,x,y):
        no=g.nodes.new(ty);no.location=(200*x,220*y);return no
    link=g.links.new
    a=node('ShaderNodeValue',-4,0);a.label='双髋共同屈曲'
    blend=a
    dr=a.outputs[0].driver_add('default_value').driver
    dr.type='SCRIPTED'
    for name,side in [('l','左'),('r','右')]:
        v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
        for b,t in zip([side+'足D','下半身'],v.targets):t.id=src;t.bone_target=b
    dr.expression='max(l,r)'
    k=node('ShaderNodeMapRange',-3,0);k.interpolation_type='SMOOTHSTEP';k.clamp=True
    link(a.outputs[0],k.inputs[0]);k.inputs[1].default_value=.47;k.inputs[2].default_value=.055
    pin=node('GeometryNodeInputNamedAttribute',-3,1);pin.data_type='FLOAT';pin.inputs['Name'].default_value='fit_back5311'
    mul=node('ShaderNodeMath',-2,0);mul.operation='MULTIPLY';link(k.outputs[0],mul.inputs[0]);link(pin.outputs[0],mul.inputs[1])
    off=node('ShaderNodeCombineXYZ',-1,0);link(mul.outputs[0],off.inputs[1])
    pin=node('GeometryNodeInputNamedAttribute',-3,-1);pin.data_type='FLOAT';pin.inputs['Name'].default_value='drape_back5311'
    mz=node('ShaderNodeMath',-2,-1);mz.operation='MULTIPLY';link(k.outputs[0],mz.inputs[0]);link(pin.outputs[0],mz.inputs[1])
    link(mz.outputs[0],off.inputs[2])
    setp=node('GeometryNodeSetPosition',0,1);link(off.outputs[0],setp.inputs['Offset'])
    link(node('NodeGroupInput',-1,1).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',1,1).inputs[0])
    for n,pp in pos.items():
        o=oo[n]
        attr(o,'fit_back5311',pull(pp,n))
        x,y,z=pp.T
        dz=-(19. if n=='0940' else 7.)*smooth(y,50,170)*smooth(z,1060,797)*smooth(abs(x),241,116)
        attr(o,'drape_back5311',dz*.001)
        m=o.modifiers.new('站姿 · 后幅与羽饰贴合','NODES');m.node_group=g
        o.update_tag()
    activate(sc,frame)
    bpy.context.view_layer.update()


