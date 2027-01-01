"""V53. Persistent surface attachment via Geometry Nodes. No script needed at playback.
All inputs are in the host's local metre coordinate system. The accessory shares its transform.
"""
import bpy
import numpy as np

def attach(sc,host,o,indices,weights,height):
    if o==host or o.type!='MESH' or host.type!='MESH':
        raise ValueError('Pass separate host and accessory mesh objects')
    mesh=o.data
    count=len(mesh.vertices)
    ids=np.asarray(indices)
    w=np.asarray(weights,dtype='f')
    h=np.asarray(height,dtype='f').reshape(-1)
    if not count or ids.shape!=(count,3) or w.shape!=ids.shape or len(h)!=count:
        raise ValueError('Expected N x 3 triangle indices, N x 3 weights and N signed offsets')
    if not np.isfinite(w).all() or not np.isfinite(h).all() or not np.isfinite(ids).all():
        raise ValueError('Non-finite triangle attachment data')
    if not ((ids==ids.astype('i')).all() and ids.min()>=0 and ids.max()<len(host.data.vertices)):
        raise IndexError('Triangle index out of range for the host mesh')
    if o.modifiers.get('V53 · 随面固定'):
        raise ValueError('Already attached')
    def write(name,kind,a):
        at=mesh.attributes.get(name)
        if at is None:at=mesh.attributes.new(name,kind,'POINT')
        if at.domain!='POINT' or at.data_type!=kind:raise ValueError(name)
        at.data.foreach_set('value',np.ascontiguousarray(a,'i' if kind=='INT' else 'f'))
    for j in range(3):
        write('v53_anchor_i'+str(j),'INT',ids[:,j])
        write('v53_anchor_w'+str(j),'FLOAT',w[:,j])
    write('v53_offset_m','FLOAT',h)
    mesh.update()
    tree=bpy.data.node_groups.new('V53 · 三角面附着 · '+o.name,'GeometryNodeTree')
    tree.is_modifier=True
    for side in ('INPUT','OUTPUT'):
        tree.interface.new_socket(name='Geometry',in_out=side,socket_type='NodeSocketGeometry')
    def make(t,x,y,label):
        n=tree.nodes.new(t);n.location=(x,y);n.label=label;n.width=174
        return n
    link=tree.links.new
    def attr(k,t,x,y):
        a=make('GeometryNodeInputNamedAttribute',x,y,k)
        a.data_type=t;a.inputs[0].default_value=k
        return a.outputs[0]
    def math(op,a,b,x,y,label):
        n=make('ShaderNodeVectorMath',x,y,label);n.operation=op
        link(a,n.inputs[0])
        if b is not None:link(b,n.inputs[3 if op=='SCALE' else 1])
        return n.outputs[0]
    gi=make('NodeGroupInput',-650,760,'装饰网格')
    go=make('NodeGroupOutput',1260,560,'固定后的网格')
    info=make('GeometryNodeObjectInfo',-1380,490,'宿主 · 变形后')
    info.transform_space='RELATIVE'
    info.inputs[0].default_value=host;info.inputs[1].default_value=False
    pos=make('GeometryNodeInputPosition',-1380,145,'宿主顶点坐标')
    p=[];q=[]
    for j in range(3):
        y=465-334*j
        ai=attr('v53_anchor_i'+str(j),'INT',-1130,y-60)
        sample=make('GeometryNodeSampleIndex',-890,y,'三角形顶点 '+str(j))
        sample.data_type='FLOAT_VECTOR';sample.domain='POINT';sample.clamp=False
        link(info.outputs['Geometry'],sample.inputs[0])
        link(pos.outputs[0],sample.inputs[1]);link(ai,sample.inputs[2])
        p.append(sample.outputs[0])
        aw=attr('v53_anchor_w'+str(j),'FLOAT',-660,y-85)
        q.append(math('SCALE',p[-1],aw,-440,y,'权重 '+str(j)))
    q01=math('ADD',q[0],q[1],-200,410,'加权和')
    center=math('ADD',q01,q[2],40,415,'重心插值')
    a=math('SUBTRACT',p[1],p[0],-380,-515,'P1 − P0')
    b=math('SUBTRACT',p[2],p[0],-380,-770,'P2 − P0')
    normal=math('CROSS_PRODUCT',a,b,-140,-535,'三角面法向')
    unit=math('NORMALIZE',normal,None,80,-510,'单位法向')
    offset=attr('v53_offset_m','FLOAT',80,-725)
    dep=math('SCALE',unit,offset,325,-445,'带符号的离面距离')
    target=math('ADD',center,dep,655,310,'最终位置')
    sp=make('GeometryNodeSetPosition',960,560,'逐点附着')
    link(gi.outputs[0],sp.inputs[0]);link(target,sp.inputs[2]);link(sp.outputs[0],go.inputs[0])
    mod=o.modifiers.new('V53 · 随面固定','NODES')
    mod.node_group=tree
    o.update_tag()
    if sc==bpy.context.scene:bpy.context.view_layer.update()
    return dict(host=host.name,mesh=o.name,vertices=count,group=tree.name,modifier=mod.name,
                max_offset_m=float(abs(h).max()),max_weight_sum_error=float(abs(w.sum(1)-1).max()))

