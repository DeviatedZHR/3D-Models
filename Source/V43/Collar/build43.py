"""V42 -> V43 detached clavicle ribbons to parametrically shaded skinned surface.
Run from an isolated Blender --factory-startup --offline-mode --disable-autoexec -b.
No scene scripts, no topology edits to skin, clothing, face, hair, skeleton, motion or weights.
"""
from pathlib import Path
import bpy,json,hashlib,sys,numpy as np
p=Path(__file__).resolve().parent
src=p.parents[1]/'V42'
DST=p.parent
REST='V43_CollarRest'
NODE='V43 · 锁骨 · 贴肤明暗'
def xyz(rows,key='co'):
    a=np.empty((len(rows),3),'f');rows.foreach_get(key,a.ravel());return a
def set_rest(o):
    me=o.data
    assert REST not in me.attributes
    # Sample the A-pose *after* weights, just before smoothing. Keep every
    # deform modifier live. Attribute interpolation then follows the surface.
    subs=[m for m in o.modifiers if m.type=='SUBSURF' and m.show_viewport]
    try:
        for m in subs:m.show_viewport=False
        bpy.context.view_layer.update()
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        origin=xyz(ev.data.vertices);assert len(origin)==len(me.vertices)
    finally:
        for m in subs:m.show_viewport=True
        bpy.context.view_layer.update()
    if subs:
        # Catmull-Clark positions and generic vector attributes do not share
        # the same interpolation kernel. Recover Blender's actual attribute
        # stencil in memory, then solve for UVW coordinates only.
        n=len(origin);smp=xyz(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)
        matrix=np.zeros((len(smp),n),np.float32)
        for batch in range(0,n,60):
            labels=[]
            for k in range(batch,min(n,batch+60),3):
                name='Tmp43_'+str(k)
                target=me.attributes.new(name,type='FLOAT_VECTOR',domain='POINT')
                v=np.zeros((n,3),np.float32)
                for j in range(min(n-k,3)):v[k+j,j]=1
                target.data.foreach_set('vector',v.ravel())
                labels.append((name,k))
            me.update()
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            ev=o.evaluated_get(dg)
            tmp=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
            for name,k in labels:matrix[:,k:k+3]=xyz(tmp.attributes[name].data,'vector')[:,:min(n-k,3)]
            ev.to_mesh_clear()
            for name,k in labels:me.attributes.remove(me.attributes[name])
        assert abs(matrix.sum(axis=1)-1).max()<.001
        # Prioritize the visible clavicle band; unrelated attributes are absent.
        X,Y,Z=smp.T
        roi=(abs(Z-1.36)<.022)&(Y<.006)&(abs(X)>.043)&(abs(X)<.11)
        w=1+40*roi[:,None].astype('f')
        a=(matrix*w).astype('d');b=(smp*w).astype('d')
        origin=np.linalg.solve(a.T@a+np.eye(n)*.012,a.T@b+.012*origin).astype('f')
        delta=matrix@origin-smp
        print('Mask-coordinate error, visible band mm',np.percentile(np.linalg.norm(delta[roi],axis=1)*1000,[0,50,95,100]),flush=True)
    a=me.attributes.new(REST,type='FLOAT_VECTOR',domain='POINT')
    orig=np.asarray(o.matrix_world,dtype='f')
    v=np.asarray(origin@orig[:3,:3].T+orig[:3,3],'f')
    a.data.foreach_set('vector',np.ascontiguousarray(v).ravel())
    me.update()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    ev=o.evaluated_get(dg)
    m=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg)
    diff=xyz(m.attributes[REST].data,'vector')-xyz(m.vertices)
    err=float(np.max(np.linalg.norm(diff,axis=-1))*1000)
    ev.to_mesh_clear()
    print(o.name,'rest discrepancy mm',err,flush=True)
    return dict(all_max=err,clavicle_max=float(np.linalg.norm(diff[roi],axis=1).max()*1e3)if subs else err)
def group():
    tree=bpy.data.node_groups.new(NODE,'ShaderNodeTree')
    for key,dft,mn,mx in [('肩光增益',.038,0.,.12),('下沿深度',.028,0.,.12),('肩光宽度',.0037,.001,.01),('下沿宽度',.0047,.001,.015)]:
        sk=tree.interface.new_socket(name=key,in_out='INPUT',socket_type='NodeSocketFloat')
        sk.min_value=mn;sk.max_value=mx;sk.default_value=dft
        if '宽度' in key:sk.subtype='DISTANCE'
    tree.interface.new_socket(name='局部乘数',in_out='OUTPUT',socket_type='NodeSocketFloat')
    nodes=tree.nodes
    def mk(ty,x,y,label):
        no=nodes.new(ty);no.location=(x*204,y*240);no.label=label;return no
    g=mk('NodeGroupInput',9,1,'参数 · 长度为米')
    a=mk('ShaderNodeAttribute',0,0,'蒙皮前的肩颈坐标');a.attribute_name=REST
    c=mk('ShaderNodeSeparateXYZ',1,0,'Z 向上');tree.links.new(a.outputs['Vector'],c.inputs[0])
    def link(v,s):
        if isinstance(v,(int,float)):s.default_value=v
        else:tree.links.new(v,s)
    def m(op,x,y,a,b=0,label=''):
        no=mk('ShaderNodeMath',x,y,label);no.operation=op
        link(a,no.inputs[0]);link(b,no.inputs[1]);return no.outputs[0]
    def smooth(x,y,v,a,b,invert=False,label=''):
        no=mk('ShaderNodeMapRange',x,y,label);no.interpolation_type='SMOOTHSTEP'
        for j,w in enumerate([v,a,b,float(invert),float(not invert)]):link(w,no.inputs[j])
        return no.outputs[0]
    # u is distance along the clavicle, mirrored about the sagittal plane.
    ax=m('ABSOLUTE',2,1,c.outputs['X'],label='左右对称')
    u=m('DIVIDE',4,1,m('SUBTRACT',3,1,ax,.044),.064,'内外起止 · 44–108 mm')
    # Clamp u to [0,1] while retaining a linear transverse profile.
    u.node.use_clamp=True
    sy=m('MULTIPLY',5,-1,u,.028)
    ey=m('SUBTRACT',6,-1,m('ADD',5,-2,c.outputs['Y'],.042),sy,'肩峰前后坐标')
    h1=m('MULTIPLY',6,1,smooth(5,1,u,0,.77),-.00495)
    h2=m('MULTIPLY',6,0,m('MULTIPLY',5,0,u,u),.00045)
    h=m('ADD',8,0,m('ADD',7,0,h1,h2),1.3622,'弧形中线')
    dz=m('SUBTRACT',9,0,c.outputs['Z'],h)
    dd=m('ADD',11,-1,m('MULTIPLY',10,-2,ey,.66),m('MULTIPLY',10,-1,dz,.75),'沿皮肤切面的有号距离')
    d2=m('ADD',12,-2,dd,.0049,'下侧软过渡')
    length=m('MULTIPLY',9,3,smooth(7,4,u,0,.22,label='内端渐入'),smooth(7,2.4,u,.69,1,True,'外端淡出'))
    gate=m('MULTIPLY',12,3,length,smooth(11,2,m('ABSOLUTE',10,2,dz),.012,.023,True,'排除后颈及远端'),'区域遮罩')
    def lobe(y,d,width,gain,name):
        n=m('DIVIDE',13,y,d,width)
        sq=m('MULTIPLY',14,y,n,n)
        a=m('EXPONENT',16,y,m('MULTIPLY',15,y,sq,-1.))
        return m('MULTIPLY',17,y,a,gain,name)
    lit=lobe(0,dd,g.outputs[2],g.outputs[0],'宽而浅的亮带')
    shade=lobe(-2,d2,g.outputs[3],g.outputs[1],'相邻暗面')
    v=m('ADD',20,0,1.,m('MULTIPLY',19,0,gate,m('SUBTRACT',18,0,lit,shade)))
    out=mk('NodeGroupOutput',21,0,'无属性处返回 1');link(v,out.inputs[0])
    return tree
def attach(o):
    mat=o.data.materials[0];assert mat.name=='34 · 肤色 · 身体'
    nt=mat.node_tree;emit=nt.nodes['Emission'];src=emit.inputs['Color'].links[0].from_socket
    # Preserve source color and light; only apply the local scalar before emission.
    for n in nt.nodes:
        if n.location.x>=emit.location.x and n!=emit:n.location.x+=620.
    emit.location.x+=620.
    g=nt.nodes.new('ShaderNodeGroup');g.name=g.label=NODE;g.node_tree=group()
    g.width=250;g.location=(6430,-290)
    s=nt.nodes.new('ShaderNodeVectorMath');s.name='V43_CollarTint';s.label='锁骨明暗 · 无额外壳层';s.operation='SCALE';s.location=(6770,-40)
    nt.links.new(src,s.inputs[0]);nt.links.new(g.outputs[0],s.inputs['Scale']);nt.links.new(s.outputs[0],emit.inputs['Color'])
def save(role):
    prev=next(src.glob('*V42-'+role+'.blend'));dest=DST/prev.name.replace('-V42-','-V43-')
    if dest.exists() and '--replace-generated' not in sys.argv:
        raise FileExistsError('Rebuild only in a fresh directory to protect existing V43 files')
    bpy.ops.wm.open_mainfile(filepath=str(prev),load_ui=False,use_scripts=False)
    s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
    s.frame_set(1);bpy.context.view_layer.update()
    game='运行' in role
    removed=['Game_0560','Game_0561']if game else['锁骨 · 光泽','锁骨 · 光泽.001']
    o=s.objects['Game_0559'if game else '肩颈 · 挂领内侧']
    before={'filename':prev.name,'removed':removed,'skin':o.name,'restError_mm':set_rest(o),'meshes_before':len(s.objects)}
    attach(o)
    for name in removed:
        obj=s.objects[name]
        assert len(obj.children)==0 and len(obj.users_scene)==1 and obj.users==1
        data=obj.data;bank=bpy.data.meshes if obj.type=='MESH' else bpy.data.curves
        bpy.data.objects.remove(obj,do_unlink=True)
        if not data.users:bank.remove(data)
    msg=bpy.data.texts.new('00 · V43 肩颈与眼型基线')
    msg.write('基石少女 · V43 · '+role+'\n来自 '+prev.name+'。肩颈高光使用 V43_CollarRest 的插值坐标，替换两条独立胸骨高光实体。完整保留肩颈原表面及动作。\nV34 上睑弓高是锁定基准，lidRest = 0。网站使用独立的角色数据和 GLSL。保留全部原始署名与个人研究使用限制。')
    s['KeystoneVersion']='43'
    before['after']=len(s.objects)
    bpy.context.preferences.filepaths.save_version=0

    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('SAVED',dest,flush=True)
    return before
if __name__=='__main__':
    if '--master' in sys.argv:
        log=[json.loads((p/'build.json').read_text('utf8'))[0],save('制作母版')]
    else:log=[save(role)for role in ['游戏运行版','制作母版']]
    (p/'build.json').write_text(json.dumps(log,ensure_ascii=False,indent=2),'utf8')

