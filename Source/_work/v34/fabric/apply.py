"""V34 | Preserve PMX UV and split indices, shade the static outfit and jewelry."""
import bpy
from collections import Counter

prefixes=('31 ·','33 ·','视频补件','腰袢座','腰部悬扣','腰扣 ·','发卡 ·','镂空星 ·','长棱 ·','四芒银心','垂尖','海蓝指环','银边.R')
# shadow, lighting, specular threshold, intensity, edge, roughness, optical metallic, physical fraction
profiles={
  'blue':((.266,.230,.442),(.52,.47,.63),.80,.003,.017,.81,0.,.15),
  'dress':((.62,.61,.72),(1.06,.99,.985),.85,.019,.061,.73,0.,.17),
  'sock':((.63,.64,.78),(1.01,.985,1.03),.82,.025,.056,.76,0.,.15),
  'silk':((.52,.54,.72),(1.04,.99,1.02),.935,.092,.102,.44,0.,.18),
  'inset':((.46,.42,.59),(.92,.88,.93),.84,.008,.016,.69,0.,.15),
  'sole':((.40,.40,.52),(.78,.77,.83),.94,.009,.012,.60,0.,.14),
  'leather':((.43,.42,.49),(.86,.83,.93),.973,.14,.063,.32,.06,.18),
  'metal':((.21,.22,.30),(.739,.713,.756),.983,.427,.195,.32,.76,.20),
  'enamel':((.31,.33,.43),(.86,.86,.94),.971,.17,.067,.35,.35,.16),
  'stitch':((.57,.60,.78),(.97,.97,1.),.87,.021,.02,.71,0.,.14)
}
def familyof(kind,name):
    if kind in ('coat','hood','sleeve','cuff') or '内衬' in name: return 'blue'
    if kind in ('linen','lace','collar','dress'): return 'dress'
    if kind in ('silk','ribbon'): return 'silk'
    if '绣线' in name: return 'stitch'
    if any(s in name for s in ('釉','夜蓝','海蓝')): return 'enamel'
    return kind if kind in profiles else 'metal'

def shade(m,kind,family,src):
    T=m.node_tree; N=T.nodes; N.clear()
    levels=Counter()
    def node(t,label,x,y=None):
        n=N.new('ShaderNode'+t); n.label=label
        if y is None: y=levels[x]; levels[x]+=1
        n.location=(x*250,-y*480); n.width=195
        return n
    def setin(p,x):
        if isinstance(x,bpy.types.NodeSocket): T.links.new(x,p)
        else: p.default_value=x
    def mix(mode,f,a,b,x,label):
        n=node('MixRGB',label,x);n.blend_type=mode
        setin(n.inputs[0],f);setin(n.inputs[1],a);setin(n.inputs[2],b)
        return n.outputs[0]
    def calc(mode,a,b,x,label):
        n=node('Math',label,x);n.operation=mode;setin(n.inputs[0],a);setin(n.inputs[1],b)
        return n.outputs[0]
    def vec(mode,a,b,x,label):
        n=node('VectorMath',label,x);n.operation=mode;setin(n.inputs[0],a)
        if b is not None: setin(n.inputs[1],b)
        return n.outputs[1 if mode=='DOT_PRODUCT' else 0]
    def rng(v,lo,hi,x,label,p=0.,q=1.):
        n=node('MapRange',label,x); n.interpolation_type='SMOOTHSTEP'
        for i,a in enumerate((v,lo,hi,p,q)): setin(n.inputs[i],a)
        return n.outputs[0]
    shadow,lit,exponent,shine,edge,rough,metal,physical=profiles[family]
    g=node('NewGeometry','世界空间',-7)
    l=node('Group','统一光向及轮廓光',-7);l.node_tree=bpy.data.node_groups['34 · 光照方向']
    normal=g.outputs['Normal']; view=g.outputs['Incoming']; lamp=l.outputs[0]
    ndl=vec('DOT_PRODUCT',normal,lamp,-6,'法线朝光')
    ndv=vec('DOT_PRODUCT',normal,view,-6,'观察夹角')
    half=vec('NORMALIZE',vec('ADD',view,lamp,-6,'双向入射'),None,-5,'半程向量')
    ndh=vec('DOT_PRODUCT',normal,half,-4,'切面响应')
    if src:
        uv=node('UVMap','原作 UV',-7);uv.uv_map='PMX_UV'
        im=node('TexImage','原始绘色 • sRGB',-6); im.image=src; im.interpolation='Linear'
        setin(im.inputs[0],uv.outputs[0]);base=im.outputs[0]
        if kind=='hood':
            sep=node('SeparateXYZ','领缘色域',-5); setin(sep.inputs[0],base)
            ratio=calc('SUBTRACT',sep.outputs[0],sep.outputs[2],-4,'暖色边缘')
            mask=rng(ratio,-.034,.012,-3,'原图肤色色溢出')
            base=mix('MIX',mask,base,(.031,.048,.122,1),-2,'翻领内缘')
            base=mix('MIX',g.outputs['Backfacing'],base,(.017,.032,.094,1),-1,'领里')
    else:
        inp=node('RGB','保留局部饰品配色',-6)
        inp.outputs[0].default_value=(*[v*(.52 if '铂银' in m.name else 1) for v in m.diffuse_color[:3]],1)
        base=inp.outputs[0]
    # A soft key terminator followed by a much wider light-facing slope.
    core=rng(ndl,-.056,.332,-3,'明暗交界',0.,.56)
    broad=rng(ndl,-.08,.92,-2,'漫反射长过渡',0.,.44)
    diffuse=calc('ADD',core,broad,-1,'布面层次')
    tint=mix('MIX',diffuse,(*shadow,1),(*lit,1),0,'冷暗暖明')
    if family=='blue':
        y=vec('DOT_PRODUCT',base,(.2126,.7152,.0722),0,'刺绣亮度')
        restore=rng(y,.09,.40,1,'保留提花',0.,.17)
        tint=mix('MIX',restore,tint,(1.,1.,1.,1),2,'补偿浅纹')
    albedo=mix('MULTIPLY',1.,base,tint,3,'织物本色')
    key=rng(ndh,exponent,1.,-3,'定向高光',0.,shine)
    if family in ('metal','leather','enamel'):
        # Two narrow facing zones approximating a studio reflection without a matcap.
        refl=vec('REFLECT',vec('SCALE',view,None,-5,'反向视线'),normal,-4,'环境反射方向')
        refl.node.inputs[0].links[0].from_node.inputs['Scale'].default_value=-1.
        band=vec('DOT_PRODUCT',refl,(.24,.03,.97),-3,'天际方向')
        strip=calc('SUBTRACT',rng(band,.23,.38,-2,'反射下沿'),rng(band,.39,.61,-2,'反射上沿'),-1,'切面亮带')
        key=calc('ADD',key,calc('MULTIPLY',strip,.135 if family=='metal' else .035,0,'环境亮度'),1,'双层高光')
    c=mix('ADD',key,albedo,(1.,.977,.945,1.),4,'受光高光')
    ao=node('AmbientOcclusion','局部接缝 • 9 mm',1)
    ao.samples=3;ao.inputs['Distance'].default_value=.009
    strength=rng(ao.outputs['AO'],0.,1.,2,'接触阴影限幅',.145 if family=='blue' else .115,0.)
    c=mix('MULTIPLY',strength,c,(.06,.08,.25,1.),5,'缝合与嵌套')
    facing=rng(ndv,.055,.48,-4,'边缘织物反射',edge,0.)
    edgeglow=calc('MULTIPLY',facing,l.outputs[1],-2,'逆光系数')
    c=mix('ADD',edgeglow,c,(.78,.87,1.,1.),6,'冷轮廓')
    line=rng(ndv,.008,.102,-3,'掠角边线',.23,0.)
    c=mix('MULTIPLY',line,c,(.12,.11,.29,1),7,'压住极侧缘')
    em=node('Emission','分区着色',8);setin(em.inputs[0],c)
    bs=node('BsdfPrincipled','现场光 • 接触与反射',8)
    setin(bs.inputs['Base Color'],base)
    bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    bs.inputs['Specular IOR Level'].default_value=.15 if not metal else .46
    if family=='silk':bs.inputs['Anisotropic'].default_value=.38
    mixsh=node('MixShader','保留实际灯光',9)
    setin(mixsh.inputs[0],physical);setin(mixsh.inputs[1],em.outputs[0]);setin(mixsh.inputs[2],bs.outputs[0])
    out=node('OutputMaterial','Cycles',10);setin(out.inputs['Surface'],mixsh.outputs[0])
    m.cycles.emission_sampling='NONE'
    m.roughness=rough;m.metallic=metal

def apply(s):
    assert s.name.startswith('01') and bpy.data.node_groups.get('34 · 光照方向')
    cache={}; records=[]; objs=[]
    for o in s.objects:
        if not o.name.startswith(prefixes): continue
        assert len(o.users_scene)==1 and o.data.users==1,o.name
        objs.append(o.name)
        for j,m in enumerate(o.data.materials):
            if m is None: continue
            k=o.get('pmx_kind','accessory')
            a=(m.name,k)
            if a not in cache:
                F=familyof(k,m.name)
                src=next((n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None)
                if o.name.startswith('31 ·'):assert src and 'PMX_UV' in o.data.uv_layers,o.name
                z=m.copy(); z.name='34 · '+m.name
                z['V34.kind']=k if k!='accessory' else F; z['V34.family']=F
                shade(z,k,F,src)
                records.append(dict(old=m.name,new=z.name,family=F,kind=k,image=src.name if src else None))
                cache[a]=z
            o.data.materials[j]=cache[a]
    return dict(objects=objs,materials=records,profiles=profiles)


