"""Transient rear clasp clearance, in metres. Suit remains fixed at full sit and rest."""
from base5311 import bpy

def apply(s,oo,src):
    for label,expr,x0,x1,x2,travel in (
        ('0610','min(l,r)',.085,.775,1.22,.0154),
        ('0727','max(l,r)',.317,.764,1.10,.0064)):
        g=bpy.data.node_groups.new('Y5 · 过渡段羽饰底座 '+label,'GeometryNodeTree')
        for io in ('INPUT','OUTPUT'):
            g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
        def node(typ,x,y):
            no=g.nodes.new(typ);no.location=(x*205,y*245);return no
        link=g.links.new
        a=node('ShaderNodeValue',-4,0);a.label='双侧髋相对骨盆夹角'
        dr=a.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
        for name,side in zip(('l','r'),('左','右')):
            v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
            for tg,b in zip(v.targets,(side+'足D','下半身')):
                tg.id=src;tg.bone_target=b
        dr.expression=expr
        mul=node('ShaderNodeMath',-2,0);mul.operation='MULTIPLY'
        for i,lo,hi,out in ((0,x0,x1,travel),(1,x2,x1,1.)):
            k=node('ShaderNodeMapRange',-3,1-2*i);k.interpolation_type='SMOOTHSTEP';k.clamp=True
            k.inputs[1].default_value=lo;k.inputs[2].default_value=hi;k.inputs[4].default_value=out
            link(a.outputs[0],k.inputs[0]);link(k.outputs[0],mul.inputs[i])
        off=node('ShaderNodeCombineXYZ',-1,0);link(mul.outputs[0],off.inputs[1])
        setp=node('GeometryNodeSetPosition',0,1);link(off.outputs[0],setp.inputs['Offset'])
        link(node('NodeGroupInput',-1,1).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',1,1).inputs[0])
        m=oo[label].modifiers.new('Y5 · 羽饰底座过渡回弹','NODES');m.node_group=g;oo[label].update_tag()
    bpy.context.view_layer.update()
