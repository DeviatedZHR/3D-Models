"""Blender 5.3.1 background build.
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V51.2/Tools/studio.py -- save render
  blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P V51.2/Tools/studio.py -- verify
Optional tokens: cpu, angles e.g. 0 35 90, inner-only, missing, test (D1-only rehearsal in Temp/Studio).
"""
from pathlib import Path
import bpy, sys, json, hashlib, math, numpy as np
from mathutils import Matrix
sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]
ARCHIVE = BASE.parent / 'V51.1/Blender/V51.1-三套试衣.blend'
TEMP = BASE / 'Temp'
ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
TEST = 'test' in ARGS
SCRATCH = TEMP / 'Studio'
OUTPUT = SCRATCH if TEST else BASE / 'Review'
BLEND = (SCRATCH if TEST else BASE / 'Blender') / 'V51.2-四组试衣.blend'
REPORT = (SCRATCH if TEST else BASE / 'Audit') / 'studio.json'
MODELS = {'D1':'原型收腰','E1':'舒展收腰','E2':'自然舒展','E3':'长腰对照'}
LAYERS = {'coat':'01  全装','form':'02  量体','inner':'03  内搭'}
ANGLES = [int(a) for a in ARGS if a.lstrip('-').isdigit()] or ([0,35] if TEST else [0,35,90,-35,-90,135,-135,180])
CELL = 1.36
def source(k):
    return TEMP / ('fit-D1.npz' if TEST else 'fit-'+k+'.npz')
def arr(xs, attr, n=1, dtype='i'):
    result = np.empty(n*len(xs),dtype)
    xs.foreach_get(attr,result)
    return result.reshape(-1,n) if n>1 else result
def coords(me):
    return arr(me.vertices,'co',3,'f')
def category(i):
    if i == 972: return '01  身体'
    if 9<=i<=558: return '00  头发与五官'
    if i in (946,975,973,947,945): return '02  内搭与内裙'
    if i in (944,951,952,953): return '03  侧裙与扣件'
    if i in (937,940,943,974): return '04  外套与肩缝'
    if i in (935,936,938,939,941,942,954,955,956): return '05  连肩袖与袖口'
    if 959<=i<=966: return '08  鞋袜'
    if 610<=i<845 or 1<=i<=8: return '09  腰袢与长飘带'
    return '06  领饰与小件'
def included(layer, i):
    if layer=='coat': return True
    if layer=='form': return 9<=i<=558 or 961<=i<=964 or i==972
    return category(i)[:2] in ('00','01','02','08')
def build():
    # Append the published D1 topology and its studio. No D2/D3 outfits or external rigs are loaded.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b = bpy.data
    with bpy.data.libraries.load(str(ARCHIVE),link=False) as (fr,to):
        to.worlds = ['冷灰环境']
        to.objects = ['正交相机','Studio','Studio.001','Studio.002']
        to.meshes = [m for m in fr.meshes if m.startswith(('D · Game_', '1 · Game_'))]
    base = {int(m.name[-4:]):m for m in to.meshes if m.name!='D · Game_0972'}
    suit = next(m for m in to.meshes if m.name=='D · Game_0972')
    assert len(base)==127 and np.array_equal(coords(suit),coords(base[972]))
    measurement = arr(suit.polygons,'material_index')
    assert np.array_equal(arr(suit.loops,'vertex_index'),arr(base[972].loops,'vertex_index'))
    groups = {}
    scene_set = {}
    for layer,title in LAYERS.items():
        sc = bpy.context.scene if layer=='coat' else b.scenes.new(title)
        scene_set[layer] = sc
        sc.name = title+'    /    D1   E1   E2   E3'
        sc.world = to.worlds[0]
        for light in to.objects:
            obj = light if layer=='coat' else light.copy()
            sc.collection.objects.link(obj)
            if obj.type=='CAMERA':
                sc.camera = obj
                obj.location.z = .876
                obj.data.ortho_scale = 4*CELL
        sc.unit_settings.system='METRIC'
        sc.unit_settings.length_unit='MILLIMETERS'
        sc.render.engine='CYCLES'
        sc.cycles.device='CPU'
        sc.cycles.samples=12
        sc.cycles.use_denoising=True
        sc.cycles.max_bounces=2
        sc.cycles.diffuse_bounces=1
        sc.render.resolution_percentage=100
        sc.render.resolution_x=3264
        sc.render.resolution_y=1116
        sc.render.use_compositing=False
        sc.render.use_sequencer=False
        sc.render.film_transparent=True
        sc.view_settings.view_transform='Standard'
        sc.render.image_settings.file_format='WEBP'
        sc.render.image_settings.color_mode='RGBA'
        sc.render.image_settings.quality=96
        sc.render.filepath='//../Temp/'+layer+'-preview.webp'
    for j,(k,label) in enumerate(MODELS.items()):
        pieces = {}
        with np.load(source(k)) as fit:
            assert set(fit.files)-{'Game_0012'} == {f'Game_{i:04d}' for i in base}
            for i,me in sorted(base.items()):
                q = fit[f'Game_{i:04d}']
                assert q.shape==(len(me.vertices),3) and np.isfinite(q).all()
                if k=='D1' or (9<=i<=558 or 961<=i<=964):
                    assert np.array_equal(q,coords(me)),(k,i)
                    part = me
                else:
                    part = me.copy()
                    part.name = f'{k} · Game_{i:04d}'
                    part.vertices.foreach_set('co',q.astype('f',copy=False).ravel())
                    part.update()
                pieces[i] = part
        # Copy the exact face-assignment index, allowing the colour edge to move with the mesh.
        gray = suit if k=='D1' else pieces[972].copy()
        if k!='D1':
            gray.name=k+' · 量体'
            gray.polygons.foreach_set('material_index',measurement)
        for layer,sc in scene_set.items():
            pref = LAYERS[layer][:2]+' · '+k
            outer = b.collections.new(pref+'  '+label)
            sc.collection.children.link(outer)
            root = b.objects.new(pref+' · 原点',None)
            outer.objects.link(root)
            root.empty_display_size=.06
            root.location=((j-1.5)*CELL,0,0)
            groups[layer,k]=root
            cols={}
            for i,part in pieces.items():
                if not included(layer,i): continue
                cat=category(i)
                if cat not in cols:
                    cols[cat]=b.collections.new(pref+' / '+cat)
                    outer.children.link(cols[cat])
                data=gray if layer!='coat' and i==972 else part
                ob=b.objects.new(pref+f' / {i:04d}',data)
                cols[cat].objects.link(ob)
                ob.parent=root
    for screen in b.screens:
        for ar in screen.areas:
            if ar.type!='VIEW_3D': continue
            sp=ar.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='BOTH'
            rv=sp.region_3d
            rv.view_location=(0,0,.87)
            rv.view_distance=4.15
            rv.view_rotation=Matrix.Rotation(math.pi/2,4,'X').to_quaternion()
            rv.view_perspective='ORTHO'
    info=b.texts.new('V51.2 · 试衣说明.txt')
    info.write('基石少女 V51.2　|　独立静态选型　|　原型 · 宁嗲我叫那路多\n')
    info.write('三个场景均从左至右排列 D1 原型收腰、E1 舒展收腰、E2 自然舒展、E3 长腰对照。\n')
    info.write('01 全装可展开衣片集合。02 量体与 03 内搭共用同一套量体色区，按 D1 的面序着色，表面没有额外加厚。\n')
    info.write('仅供个人研究。未绑定骨架与动作，未携带物理缓存、参考角色网格或最终贴图。\n')
    bpy.context.window.scene=scene_set['coat']
    bpy.context.view_layer.update()
    if 'save' in ARGS:
        assert TEST or not BLEND.exists(), 'Refusing to overwrite '+str(BLEND)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),compress=True)
    return scene_set,groups

def render(scene_set,groups):
    backend='CPU'
    if 'cpu' not in ARGS:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX','CUDA'):
            try:
                prefs.compute_device_type=kind
                prefs.refresh_devices()
                if any(d.type==kind for d in prefs.devices):
                    for d in prefs.devices: d.use=d.type==kind
                    backend=kind
                    break
            except (TypeError,RuntimeError): continue
    print('Cycles device',backend,flush=True)
    for a in ANGLES:
        for layer,sc in scene_set.items():
            if 'inner-only' in ARGS and layer!='inner': continue
            suffix='.png' if TEST else '.webp'
            out=OUTPUT/f'{layer}-{a}{suffix}'
            if 'missing' in ARGS and out.is_file() and out.stat().st_size>0: continue
            for key in MODELS: groups[layer,key].rotation_euler.z=math.radians(-a)
            if TEST:
                sc.render.resolution_percentage=50
                sc.cycles.samples=4
                sc.render.image_settings.file_format='PNG'
            sc.cycles.device='CPU' if backend=='CPU' else 'GPU'
            sc.render.filepath=str(out)
            bpy.context.window.scene=sc
            bpy.context.view_layer.update()
            assert 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name)
            assert out.is_file()
            print('Complete',out.name,flush=True)
def verify():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND),load_ui=False,use_scripts=False)
    b=bpy.data
    assert len(b.scenes)==3 and not (b.actions or b.armatures or b.libraries)
    result={'blend':BLEND.name,'sha256':hashlib.sha256(BLEND.read_bytes()).hexdigest(),
            'blender':bpy.app.version_string,'scenes':{}}
    ref_color=None
    shared={}
    for key,sc in zip(LAYERS,b.scenes):
        assert sc.name.startswith(LAYERS[key])
        assert sc.camera.data.type=='ORTHO' and abs(sc.camera.data.ortho_scale-4*CELL)<1e-6
        assert abs(sc.camera.location.z-.876)<1e-6
        assert sc.render.resolution_x==3264 and sc.render.resolution_y==1116
        roots=sorted((o for o in sc.objects if o.type=='EMPTY'),key=lambda o:o.location.x)
        assert len(roots)==4
        counts={}
        for j,(k,root) in enumerate(zip(MODELS,roots)):
            assert k in root.name and abs(root.location.x-(j-1.5)*CELL)<1e-6 and abs(root.rotation_euler.z)<1e-6
            objects={int(x.name.split(' / ')[-1]):x for x in root.children}
            with np.load(source(k)) as fit:
                assert set(objects)=={int(n[-4:]) for n in fit.files if n!='Game_0012' and included(key,int(n[-4:]))}
                for i,ob in objects.items():
                    assert ob.type=='MESH' and np.array_equal(coords(ob.data),fit[f'Game_{i:04d}']),(key,k,i)
                    if 9<=i<=558 or 961<=i<=964:
                        assert shared.setdefault(i,ob.data)==ob.data
                    if i==972 and key!='coat':
                        ids=arr(ob.data.polygons,'material_index')
                        if ref_color is None: ref_color=ids
                        assert np.array_equal(ref_color,ids)
            counts[k]=len(objects)
        result['scenes'][sc.name]={'verified_meshes':counts, 'max_error_mm':0}
    result['shared_head_and_foot_meshes']=len(shared)
    result['same_measurement_face_indices']=True
    result['binding']='none'
    result['actions']=0
    result['libraries']=0
    REPORT.write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    print(result,flush=True)

if TEST: SCRATCH.mkdir(exist_ok=True)
if 'save' in ARGS or 'render' in ARGS:
    scenes,models=build()
    if 'render' in ARGS: render(scenes,models)
if 'verify' in ARGS: verify()
