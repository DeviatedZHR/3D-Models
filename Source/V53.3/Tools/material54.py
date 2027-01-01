"""V54 M1. Run with Blender in background and -- source.blend out.blend audit.json."""
from pathlib import Path
import sys, hashlib, json, os
import bpy
import numpy as np
sys.dont_write_bytecode=True
TOOLS=Path(__file__).resolve().parent
sys.path.insert(0,str(TOOLS))
import skinuv54, uvcloth54
D=TOOLS.parent/'Weave'
UV=uvcloth54.UV
TEX=json.loads((D/'weave533.json').read_text(encoding='utf8'))
assert TEX['tile_mm']==uvcloth54.PERIOD and TEX['size_px']==1024
PAIRS={'Dress':'SnowSatin',**{k:'CobaltTwill' for k in ('0937','0938','0939','0940','0941','0942')}}
TAG={'SnowSatin':'白缎','CobaltTwill':'蓝斜纹'}
LEVEL={'0937':.65,'0941':.80,'0942':.80}
B=bpy.data
def filehash(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def fingerprint(sc):
    geo=hashlib.sha256();maps={}
    def arr(a,key,n,dtype='f'):
        r=np.empty(len(a)*n,dtype=dtype);a.foreach_get(key,r)
        return r
    for o in sorted(sc.objects,key=lambda x:x.name):
        if o.type!='MESH':continue
        m=o.data
        geo.update(o.name.encode())
        geo.update(np.array(o.matrix_world).tobytes())
        for r in (arr(m.vertices,'co',3),arr(m.edges,'vertices',2,'i'),arr(m.loops,'vertex_index',1,'i'),
                  arr(m.polygons,'loop_start',1,'i'),arr(m.polygons,'material_index',1,'i')):
            geo.update(r.tobytes())
        if m.shape_keys:
            for block in m.shape_keys.key_blocks:
                geo.update(block.name.encode());geo.update(arr(block.data,'co',3).tobytes())
        weights=[(v.index,w.group,w.weight) for v in m.vertices for w in v.groups]
        geo.update(np.asarray(weights,'d').tobytes())
        for l in m.uv_layers:
            if l.name in ('Skin54',UV):continue
            maps[o.name+' | '+l.name]=[l.active,l.active_render,hashlib.sha256(arr(l.data,'uv',2)).hexdigest()]
    return geo.hexdigest(),maps
def group(name):
    settings=TEX['sets'][name]
    g=B.node_groups.new('M1 · '+TAG[name]+' · 32 mm','ShaderNodeTree')
    def socket(inout,title,t='Float',val=None):
        s=g.interface.new_socket(name=title,in_out=inout,socket_type='NodeSocket'+t)
        if val is not None:s.default_value=val;s.min_value=0.;s.max_value=1.
        return s
    socket('INPUT','织纹强度',val=1.)
    for kind in ['INPUT','OUTPUT']:
        socket(kind,'底色','Color');socket(kind,'卡通色','Color')
        socket(kind,'粗糙度');socket(kind,'绒光')
    socket('OUTPUT','微法线','Vector')
    def create(t,label,x,y):
        node=g.nodes.new(t);node.label=label;node.location=x,y;node.width=185
        return node
    src=create('NodeGroupInput','原有材质',-1060,380)
    dest=create('NodeGroupOutput','织物叠加',870,220)
    coords=create('ShaderNodeUVMap',UV+' / 32 mm',-1060,-100)
    coords.uv_map=UV
    wire=g.links.new
    def plug(s,target):
        if hasattr(s,'node'):wire(s,target)
        else:target.default_value=s
    def calc(op,label,x,y,a,b):
        t=create('ShaderNodeMath',label,x,y);t.operation=op
        plug(a,t.inputs[0]);plug(b,t.inputs[1])
        return t.outputs[0]
    def tex(tag,y):
        entry=settings['maps'][tag];file=D/entry['file']
        assert filehash(file)==entry['sha256'] and entry['space']=='Non-Color'
        img=B.images.load(str(file),check_existing=False)
        img.colorspace_settings.name='Non-Color'
        assert tuple(img.size)==(1024,1024)
        img.pack()
        assert img.packed_file and hashlib.sha256(img.packed_file.data).hexdigest()==entry['sha256']
        img.filepath='//../Weave/'+file.name
        t=create('ShaderNodeTexImage',tag,-775,y)
        t.image=img;t.extension='REPEAT';t.interpolation='Linear'
        wire(coords.outputs[0],t.inputs['Vector'])
        return t.outputs['Color']
    level=src.outputs['织纹强度']
    gain=calc('MULTIPLY','线性明度倍率',-454,390,tex('Variation',450),2.)
    for i,title in enumerate(('底色','卡通色')):
        mix=create('ShaderNodeMixRGB',title+' × 织纹倍率',250,570-i*250)
        mix.blend_type='MULTIPLY'
        wire(level,mix.inputs[0]);wire(src.outputs[title],mix.inputs[1]);wire(gain,mix.inputs[2])
        wire(mix.outputs[0],dest.inputs[title])
    frac=calc('MULTIPLY','粗糙度混合量',-443,-185,level,.72)
    dif=calc('SUBTRACT','粗糙度差值',-443,15,tex('Roughness',50),src.outputs['粗糙度'])
    amt=calc('MULTIPLY','粗糙度变化',-150,-10,dif,frac)
    r=calc('ADD','保留原面料粗糙度',250,-10,src.outputs['粗糙度'],amt)
    wire(r,dest.inputs['粗糙度'])
    fib=calc('MULTIPLY','纤维绒光量',-443,-418,tex('Fiber',-370),.038 if name=='SnowSatin' else .020)
    sheen=calc('MULTIPLY','局部绒光',-150,-358,level,fib)
    wire(calc('ADD','绒光叠加',250,-358,sheen,src.outputs['绒光']),dest.inputs['绒光'])
    nm=create('ShaderNodeNormalMap','切线空间 / OpenGL +Y',250,-690)
    nm.space='TANGENT';nm.uv_map=UV
    wire(tex('NormalGL',-800),nm.inputs['Color'])
    wire(calc('MULTIPLY','微法线强度',-150,-715,level,settings['parameters']['strength']),nm.inputs['Strength'])
    wire(nm.outputs['Normal'],dest.inputs['微法线'])
    return g

def woven(src,key,group):
    mat=src.copy();mat.name='M1 · '+src.name
    tree=mat.node_tree
    def first(t):
        items=[n for n in tree.nodes if n.type==t]
        assert len(items)==1
        return items[0]
    p=first('BSDF_PRINCIPLED');em=first('EMISSION');mix=first('MIX_SHADER');end=first('OUTPUT_MATERIAL')
    nm=p.inputs['Normal']
    bump=nm.links[0].from_node if nm.is_linked else None
    if bump:
        assert bump.type=='BUMP' and not bump.inputs['Normal'].is_linked
        nm=bump.inputs['Normal']
    old=[n for n in tree.nodes if n not in (p,em,mix,end,bump)]
    x=max(n.location.x+n.width for n in old)+130
    p.location=(x+640,-70);em.location=(x+640,230);mix.location=(x+1040,200);end.location=(x+1310,200)
    if bump:bump.location=(x+360,-425)
    node=tree.nodes.new('ShaderNodeGroup')
    node.node_tree=group;node.name='M1 Weave';node.label='M1 · '+TAG[PAIRS[key]]+'  |  0–1'
    node.location=x,180;node.width=246
    node.use_custom_color=True;node.color=(.11,.28,.33)
    node.inputs['织纹强度'].default_value=LEVEL.get(key,1.)
    for pin,title in [(p.inputs['Base Color'],'底色'),(em.inputs['Color'],'卡通色'),(p.inputs['Roughness'],'粗糙度'),(p.inputs['Sheen Weight'],'绒光')]:
        if pin.is_linked:
            tree.links.new(pin.links[0].from_socket,node.inputs[title])
        else:
            node.inputs[title].default_value=pin.default_value
        tree.links.new(node.outputs[title],pin)
    tree.links.new(node.outputs['微法线'],nm)
    for n in tree.nodes:n.select=(n==node)
    tree.nodes.active=node
    assert all(l.is_valid for l in tree.links)
    return mat
def main():
    src,dest,report=[Path(v).resolve() for v in sys.argv[sys.argv.index('--')+1:]]
    assert src.is_file() and src!=dest and not dest.exists() and not report.exists(),(src,dest,report)
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(filepath=str(src))
    sc=next(s for s in B.scenes if s.get('trial')=='S1')
    bpy.context.window.scene=sc
    for s in list(B.scenes):
        if s!=sc:B.scenes.remove(s)
    sc.frame_set(0)
    obs={o.name.split(' / ')[-1]:o for o in sc.objects if o.type=='MESH'}
    pre=fingerprint(sc)
    out=dict(stage='V54-M1',source=src.name,sha256_source=filehash(src),geometry_sha256=pre[0],original_uv_count=len(pre[1]),mesh_count=sum(o.type=='MESH' for o in sc.objects),
        fingerprint='S1 mesh names, F0 world matrices, coordinates, edge & polygon topology, face material indices, all shape key coordinates and all vertex weights.',
        criteria='Basis in mm. Panel charts fit a vertical warp or sleeve axis using iterative as-rigid-as-possible minimization. Fixed diagonal where specified. Area-weighted percentiles. Scale uses square root of the UV Jacobian determinant. Anisotropy is its singular value ratio. Angle excludes nearly horizontal patches with axis projection <0.5.',
        limitations='Weave54 is an overlapping repeating coordinate field for a 32 mm sample, not a baking atlas. Phase can change across seams. It moves with cloth; stretching in poses changes pitch. Skin54 is a separate 0–1 unwrap. 0973 retains its original matte knit shader. Thin white edge piping, ribbons, lining, dark side skirt, metal and hair are unmodified.',
        shading='Linear gain = mix(1,2*Variation,level) on both original Emission and Principled colors. Principled only: roughness interpolation 0.72*level, additive Fiber sheen, NormalGL feeds existing Bump Normal or directly feeds Principled. Original shader mixture unchanged. BaseColor and Weave are not layered again.',
        uv={},materials={},packed={})
    out['skin']=skinuv54.apply(obs['0972'])
    groups={name:group(name)for name in TAG};cache={}
    for k in [*PAIRS,'0973']:
        o=obs[k];out['uv'][k]=uvcloth54.apply(o,k)
        if k not in PAIRS:continue
        assert len(o.data.materials)==1
        orig=o.data.materials[0]
        if orig not in cache:cache[orig]=woven(orig,k,groups[PAIRS[k]])
        mat=cache[orig];o.data.materials[0]=mat
        g=mat.node_tree.nodes['M1 Weave']
        assert abs(g.inputs['织纹强度'].default_value-LEVEL.get(k,1.))<1.e-6
        out['materials'][k]=dict(source=orig.name,copy=mat.name,set=PAIRS[k],level=LEVEL.get(k,1.),group=g.node_tree.name)
    for t in list(B.texts):
        if '阅览说明' in t.name:B.texts.remove(t)
    B.texts.new('00 · V54-M1 阅览说明.txt').write(
        '基石少女  /  V54-M1  织物试样\n\nS1 独立副本，F1–170 动作，F171 垂臂。\n'
        '材质预览下请放大查看白裙、蓝外衣与袖口。每个试样材质的 M1 Weave 节点有“织纹强度”输入，0 保留原外观。左右袖共享材质。\n'
        'Skin54 为人体单张无重叠 UV。Weave54 为 32 mm 重复布纹坐标，裁片可重叠，不能直接烘焙。0973 仅新增坐标。\n'
        '试样保留原卡通着色，近看可见纤维。法线、粗糙度与绒光仅作用于 Principled 分支。')
    bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
    sc['织物试样']='V54-M1 / Weave54 / 32 mm'
    sc.frame_set(0);bpy.context.view_layer.update()
    assert fingerprint(sc)==pre
    sc.frame_set(171)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    assert dest.is_file()
    bpy.ops.wm.open_mainfile(filepath=str(dest))
    assert len(B.scenes)==1 and B.scenes[0]['trial']=='S1'
    sc=B.scenes[0];assert sc.frame_current==171
    sc.frame_set(0);bpy.context.view_layer.update()
    post=fingerprint(sc)
    assert post==pre,(pre[0],post[0],pre[1]==post[1])
    out['geometry_unchanged']=post[0]==pre[0]
    out['old_uv_and_active_unchanged']=pre[1]==post[1]
    for key in TAG:
        for channel in ('NormalGL','Variation','Fiber','Roughness'):
            entry=TEX['sets'][key]['maps'][channel]
            img=B.images[entry['file']]
            assert img.colorspace_settings.name=='Non-Color' and img.packed_file
            sha=hashlib.sha256(img.packed_file.data).hexdigest()
            assert sha==entry['sha256']
            out['packed'][img.name]=sha
    out['file_images_unpacked']=[e.name for e in B.images if e.source=='FILE' and not e.packed_file]
    assert not out['file_images_unpacked']
    out.update(sha256=filehash(dest),destination=dest.name,verified_reopen=True)
    report.write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    print('M1 OK',dest,report,flush=True)
if __name__=='__main__':main()

