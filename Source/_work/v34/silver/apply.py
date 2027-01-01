"""Silver hair • V34 A-pose. Character-specific masks are packed on the existing mesh."""
import bpy

SHADER='34 · 银发｜分束、丝光与透边'
LIGHT='34 · 光照方向'
CONTROLS=[('分束明暗',.84),('束间投影',.51),('丝光', .38),('逆光透边',.775)]
def _make():
    g=bpy.data.node_groups.new(SHADER,'ShaderNodeTree')
    for title,default in CONTROLS:
        slot=g.interface.new_socket(name=title,in_out='INPUT',socket_type='NodeSocketFloat')
        slot.min_value=0.;slot.max_value=1.;slot.default_value=default
    g.interface.new_socket(name='银白发色',in_out='OUTPUT',socket_type='NodeSocketColor')
    rows={}
    def node(t,title,k):
        n=g.nodes.new(t if t.startswith('Node') else 'ShaderNode'+t)
        n.label=title;n.width=182;n.location=(-1520+236*k,440-rows.get(k,0)*354)
        rows[k]=rows.get(k,0)+1
        return n
    def wire(source,input):
        if isinstance(source,bpy.types.NodeSocket):g.links.new(source,input)
        else:input.default_value=source
    def math(op,x,y,title,k):
        n=node('Math',title,k);n.operation=op;wire(x,n.inputs[0]);wire(y,n.inputs[1]);return n.outputs[0]
    def mul(x,y,title,k):return math('MULTIPLY',x,y,title,k)
    def add(x,y,title,k):return math('ADD',x,y,title,k)
    def sub(x,y,title,k):return math('SUBTRACT',x,y,title,k)
    def vec(op,x,y,title,k):
        n=node('VectorMath',title,k);n.operation=op;wire(x,n.inputs[0])
        if y is not None:wire(y,n.inputs[1])
        return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def ramp(x,l,r,title,k):
        n=node('MapRange',title,k);n.interpolation_type='SMOOTHSTEP';n.clamp=True
        for i,a in enumerate([x,l,r]):wire(a,n.inputs[i])
        return n.outputs[0]
    def mix(x,y,t,title,k,mode='MIX'):
        n=node('MixRGB',title,k);n.blend_type=mode
        for i,a in enumerate([t,x,y]):wire(a,n.inputs[i])
        return n.outputs[0]
    def attr(key):
        n=node('Attribute','网格 · '+key,0);n.attribute_name='V32.'+key;return n.outputs['Vector']
    def split(key,title):
        n=node('SeparateXYZ',title,1);wire(attr(key),n.inputs[0]);return n.outputs[:3]
    light=node('Group','场景主光',0);light.node_tree=bpy.data.node_groups[LIGHT]
    L,rim_gain=light.outputs[:2]
    geo=node('NewGeometry','表面 与 视线',0)
    N,V=geo.outputs['Normal'],geo.outputs['Incoming']
    ridge,exposure,z=split('Depth','束脊 / 外层 / 高度')
    edge,occ,_=split('Edge','边界 / 发层遮挡 / 距离')
    tangent=node('VectorTransform','发流 · 物体至世界',1)
    tangent.vector_type='VECTOR';tangent.convert_from='OBJECT';tangent.convert_to='WORLD'
    wire(attr('Tangent'),tangent.inputs[0])
    T=vec('NORMALIZE',tangent.outputs[0],None,'发流方向',2)
    detail,shadow,shine,rim=node('NodeGroupInput','银发分区参数',0).outputs[:4]
    # Broad lit planes. Cool lilac in the nape and silver ivory on upper planes.
    nl=vec('DOT_PRODUCT',N,L,'迎光量',1)
    lightfield=add(nl,mul(z,.22,'头顶天光',1),'漫射分区',2)
    low=ramp(lightfield,-.43,.20,'暗部过渡',3)
    high=ramp(lightfield,.15,1.05,'受光面过渡',3)
    col=mix((.231,.228,.296,1),(.483,.467,.500,1),low,'深银至银灰',4)
    col=mix(col,(.728,.694,.699,1),high,'柔白亮面',5)
    layers=mix((.750,.754,.840,1),(1.016,1.008,1.007,1),exposure,'内衬与后颈冷反光',3)
    col=mix(col,layers,1.,'发束纵深',6,'MULTIPLY')
    strands=mix((.714,.724,.815,1),(1.174,1.166,1.136,1),ridge,'沿发流分束',3)
    col=mix(col,strands,detail,'主次发束',7,'MULTIPLY')
    col=mix(col,(.364,.366,.487,1),mul(edge,.42,'分缝衰减',4),'结构边缘',8,'MULTIPLY')
    col=mix(col,(.294,.272,.395,1),mul(occ,shadow,'层间软影',4),'束间遮挡',9,'MULTIPLY')
    # Kajiya-Kay half-angle lobe. Narrow glint sits within a broad soft band.
    H=vec('NORMALIZE',vec('ADD',L,V,'入射光与视线',1),None,'半向量',2)
    axis=vec('DOT_PRODUCT',T,H,'沿发束半角',3)
    tilt=mul(sub(ridge,.42,'束脊居中',2),-.152,'丝光错位',3)
    a=add(axis,tilt,'切线投影',4)
    sine2=sub(1.,mul(a,a,'投影平方',5),'切向反射',6)
    sine2=math('MAXIMUM',sine2,0.,'约束反射区间',7)
    wide=math('POWER',sine2,22.,'柔丝宽瓣',8)
    fine=math('POWER',sine2,106.,'银丝窄瓣',8)
    spec=add(mul(wide,.68,'柔光权重',9),mul(fine,.32,'窄光权重',9),'双层丝光',10)
    shield=mul(exposure,sub(1.,occ,'遮挡衰减',3),'可见度',4)
    lit=mul(ramp(nl,-.17,.53,'暗面抑制',3),shield,'受光外束',5)
    sparkle=mul(mul(ridge,lit,'纵向断续',6),shine,'丝光能量',7)
    col=mix(col,(1.01,.999,1.036,1),mul(spec,sparkle,'切向亮度',11),'珠光反射',12)
    # Silhouette and thin occlusion-free tips only. Preserve all existing fringe masks.
    nv=vec('DOT_PRODUCT',N,V,'法线掠角',2)
    fresnel=sub(1.,ramp(nv,.035,.425,'轮廓截面',4),'细窄轮廓',5)
    back=sub(1.,ramp(nl,-.34,.50,'背光界线',4),'背面透光',5)
    weight=add(.19,mul(rim_gain,.81,'场景逆光',6),'环境缘光',7)
    weight=mul(weight,mul(shield,rim,'内层抑制',5),'逆光强度',8)
    lit_edge=mul(mul(back,edge,'背光分束边缘',6),.25,'薄刃透光',7)
    rim_mask=math('MAXIMUM',fresnel,lit_edge,'透边区间',8)
    col=mix(col,(1.146,1.108,1.188,1),mul(weight,rim_mask,'轮廓光强度',9),'银蓝轮廓',13)
    wire(col,node('NodeGroupOutput','发色输出',14).inputs[0])
    return g

def apply(s):
    objects=[o for o in s.objects if o.type=='MESH' and o.name.startswith('银发 · 11 ') and not o.hide_render]
    assert len(objects)==2,[o.name for o in objects]
    g=_make()
    out={'shader':g.name,'light':LIGHT,'materials':[]}
    for o in objects:
        assert len(o.users_scene)==1 and o.data.users==1,o.name
        assert all('V32.'+a in o.data.attributes for a in ('Depth','Edge','Tangent'))
        for i,orig in enumerate(list(o.data.materials)):
            m=orig.copy();m.name='34 · '+orig.name.split(' · ',1)[-1]
            tree=m.node_tree
            old=next(n for n in tree.nodes if n.label=='32 · 轮廓边光')
            target=[l.to_socket for l in old.outputs[0].links]
            assert sorted(t.node.type for t in target)==['BSDF_DIFFUSE','EMISSION']
            n=tree.nodes.new('ShaderNodeGroup');n.node_tree=g;n.location=old.location;n.width=203
            n.label='银发 · 切向光与层间遮蔽'
            if '内衬' in o.name:
                for j,x in enumerate([.60,.44,.11,.18]):n.inputs[j].default_value=x
            for t in target:tree.links.new(n.outputs[0],t)
            saved=set()
            def keep(node):
                if node in saved:return
                saved.add(node)
                if node.parent:keep(node.parent)
                for inp in node.inputs:
                    for l in inp.links:keep(l.from_node)
            for node in tree.nodes:
                if node.type=='OUTPUT_MATERIAL':keep(node)
            for node in list(tree.nodes):
                if node not in saved:tree.nodes.remove(node)
            body=next(n for n in tree.nodes if n.label=='32 · 柔光与实景灯光')
            body.inputs[0].default_value=.091
            body.label='34 · 环境漫反射混合'
            o.data.materials[i]=m
            out['materials'].append(dict(object=o.name,source=orig.name,material=m.name,
                controls={x.name:round(x.default_value,3) for x in n.inputs},
                transparency=any(n.type=='BSDF_TRANSPARENT' for n in tree.nodes)))
    return out
