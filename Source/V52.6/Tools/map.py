"""Export raw V52.6 rest meshes, per-loop UVs, skin and local corrective deltas.

blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 1 -P Tools/map.py
Repeat with -- --verify for a read-only, array-by-array check against the Blender file.
-- --draft tt2 instead uses Temp/tt2.blend and writes the two test files to Temp.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
D = Path(__file__).resolve().parents[1]
C = bpy.context
B = bpy.data
OPTIONS = argparse.ArgumentParser()
OPTIONS.add_argument('--draft')
OPTIONS.add_argument('--verify', action='store_true')
opt = OPTIONS.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
if opt.draft:
    assert re.fullmatch('[A-Za-z0-9_-]+', opt.draft)
    directory = D / 'Temp'
    blend = directory / (opt.draft + '.blend')
    build = directory / (opt.draft + '.json')
    npz = directory / ('map-' + opt.draft + '.npz')
    handoff = directory / ('map-' + opt.draft + '.json')
else:
    blend = D / 'Blender/V52.6-基石少女.blend'
    build = D / 'Audit/build.json'
    npz = D / 'Mapping/Rest.npz'
    handoff = D / 'Mapping/handoff.json'


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def item(scene, code):
    candidates = [o for o in scene.objects if o.type == 'MESH'
                  and o.get('id524', o.get('id523')) == code]
    assert len(candidates) == 1, (scene.name, code)
    return candidates[0]


def read(collection, property_name, width=1, dtype='<i4'):
    arr = np.empty(len(collection) * width, dtype)
    collection.foreach_get(property_name, arr)
    return arr if width == 1 else arr.reshape(-1, width)


def coords(points):
    return read(points, 'co', 3, '<f4')


def basis_of(me):
    return coords(me.shape_keys.reference_key.data if me.shape_keys else me.vertices)


def slots(ob):
    return [s.material.name for s in ob.material_slots]


def groups_and_weights(ob):
    names = [g.name for g in ob.vertex_groups]
    weights = np.zeros((len(ob.data.vertices), len(names)), '<f4')
    for v in ob.data.vertices:
        for g in v.groups:
            weights[v.index, g.group] = g.weight
    return names, weights


def topology(me):
    return dict(
        edges=read(me.edges, 'vertices', 2),
        loops=read(me.loops, 'vertex_index'),
        loop_edges=read(me.loops, 'edge_index'),
        poly_start=read(me.polygons, 'loop_start'),
        poly_length=read(me.polygons, 'loop_total'),
        material_index=read(me.polygons, 'material_index'),
        smooth=read(me.polygons, 'use_smooth', 1, '?'))


def attribute(a):
    if a.data_type == 'INT16_2D':
        return np.asarray([v.value[:] for v in a.data], '<i2')
    dtype = {'INT': '<i4', 'BOOLEAN': '?', 'FLOAT': '<f4'}[a.data_type]
    return read(a.data, 'value', 1, dtype)


def uv_values(me):
    return {'uv_' + uv.name: read(uv.data, 'uv', 2, '<f4') for uv in me.uv_layers}


def register(prefix, blocks):
    for key, arr in blocks.items():
        path = prefix + '_' + key
        assert path not in records and arr.dtype.kind in 'iubf'
        assert arr.size and np.isfinite(arr).all(), path
        records[path] = arr


def accessory(scene, code, arm):
    ob = item(scene, code)
    me = ob.data
    prefix = scene['trial'] + '_' + code
    ref = item(scenes['RH21' if code == 'Metal' else 'RH0'], code) if code != 'Seat' else None
    names, weights = groups_and_weights(ob)
    skin = [i for i, name in enumerate(names) if name in arm.data.bones]
    assert skin and np.max(np.abs(weights[:, skin].sum(axis=1) - 1)) < 3e-6, prefix
    assert np.min(weights) >= 0 and np.max(weights) <= 1
    assert any(m.type == 'ARMATURE' and m.object == arm for m in ob.modifiers)
    data = topology(me)
    uv = uv_values(me)
    data.update(uv)
    if ref is not None:
        # The new ribbons are H0 meshes with revised roots, not V52.5 ribbon meshes.
        old_names, old_weights = groups_and_weights(ref)
        assert names == old_names and np.array_equal(weights, old_weights)
        assert slots(ob) == slots(ref) and uv.keys() == uv_values(ref.data).keys()
        old = topology(ref.data)
        old.update(uv_values(ref.data))
        assert all(np.array_equal(data[key], old[key]) for key in old), prefix
    me.calc_loop_triangles()
    data.update(
        position=coords(me.vertices), weights=weights,
        faces=read(me.loop_triangles, 'vertices', 3),
        tri_loops=read(me.loop_triangles, 'loops', 3),
        tri_poly=read(me.loop_triangles, 'polygon_index'),
        corner_normal=read(me.corner_normals, 'vector', 3, '<f4'))
    assert np.array_equal(data['loops'][data['tri_loops']], data['faces'])
    assert len(data['corner_normal']) == len(data['loops'])
    assert data['faces'].min() >= 0 and data['faces'].max() < len(me.vertices)
    assert data['material_index'].max() < len(slots(ob))
    assert data['poly_length'].sum() == len(me.loops)
    attrs = {}
    for a in me.attributes:
        if a.name in ('position', 'material_index') or a.name.startswith('.') or a.name in me.uv_layers:
            continue
        key = 'attr_' + a.name
        data[key] = attribute(a)
        attrs[a.name] = dict(key=key, type=a.data_type, domain=a.domain)
    parts = {}
    if code == 'Metal':
        parts = {str(i): title for i, title in enumerate(me['part_names'].split(' | '))}
        part_ids = data['attr_H21_part']
        for key in ['H0_source', 'H0_copy']:
            data[key] = np.asarray(me[key], '<i4')
        assert len(data['H0_source']) == len(data['H0_copy']) == 340
        assert data['H0_source'].max() < len(item(scenes['RH0'], '0957').data.vertices)
        assert set(data['H0_copy']) == set(data['faces'][part_ids[data['tri_poly']] == 0].ravel())
    elif code == 'Seat':
        parts = {'1': '-X 贴片和短铆柱', '2': '+X 贴片和短铆柱', '3': '横向后托梁', '4': '穿带环后方中央柱'}
        part_ids = data['attr_MountPart']
        assert names == ['V36-Rigid-Chest'] and not uv
        assert slots(ob) == [slots(item(scene, 'Metal'))[i] for i in [3, 2]]
    else:
        assert set(uv) == {'uv_PMX_UV'} and 'PMX31_source_id' in attrs
        assert np.array_equal(data['attr_PMX31_source_id'], attribute(ref.data.attributes['PMX31_source_id']))
        # fit.silk moves every key including Basis. Blender retains the H0 raw
        # mesh under those keys, so keep both streams for a lossless handoff.
        data['basis'] = basis_of(me)
        data['delta_H0'] = data['basis'] - basis_of(ref.data)
        assert np.any(data['delta_H0'])
        assert np.array_equal(data['position'], coords(ref.data.vertices))
    if parts:
        data['parts'] = part_ids[data['tri_poly']]
        assert set(data['parts']) == {int(i) for i in parts}
    keys = []
    if me.shape_keys:
        assert np.array_equal(data['basis'], coords(me.shape_keys.reference_key.data))
        for sh in me.shape_keys.key_blocks:
            if sh == me.shape_keys.reference_key:
                continue
            key = 'delta_' + sh.name
            data[key] = coords(sh.data) - coords(sh.relative_key.data)
            keys.append(dict(name=sh.name, key=key, relative=sh.relative_key.name, value=sh.value, mute=sh.mute))
    register(prefix, data)
    return dict(
        prefix=prefix, object=ob.name, mesh=me.name, slots=slots(ob), parts=parts,
        origin=('RH21.Metal' if code == 'Metal' else 'V52.6' if code == 'Seat' else 'RH0.' + code),
        source=ob.get('Source', ob.get('source_ids', '')), vertices=len(me.vertices), edges=len(me.edges),
        loops=len(me.loops), polygons=len(me.polygons), triangles=len(me.loop_triangles),
        groups=names, skin=skin, attributes=attrs, shape_keys=keys,
        uv_layers=[dict(name=u.name, key='uv_' + u.name, render=u.active_render) for u in me.uv_layers],
        matrix_world=np.asarray(ob.matrix_world).tolist(),
        modifiers=[dict(name=m.name, type=m.type, render=m.show_render) for m in ob.modifiers])


def corrective(scene, code):
    trial = scene['trial']
    prefix = trial + '_' + code
    ob = item(scene, code)
    me = ob.data
    keys = me.shape_keys
    sh = keys.key_blocks['V526_' + trial[1:]]
    assert sh.relative_key == keys.reference_key and sh.value == 1 and not sh.mute
    basis = coords(sh.relative_key.data)
    other = item(scenes['RH21'], code).data
    assert np.array_equal(basis, basis_of(other)), prefix
    assert np.array_equal(read(me.loops, 'vertex_index'), read(other.loops, 'vertex_index'))
    target = coords(sh.data)
    delta = target - basis
    assert np.allclose(basis + delta, target, atol=1e-8, rtol=0)
    changes = np.linalg.norm(delta, axis=1)
    assert np.any(changes > 0), prefix
    data = dict(delta=delta)
    attr = me.attributes.get('V526_Pressure')
    assert bool(attr) == (trial == 'RP3' and code != '0972')
    if attr:
        pressure = attribute(attr)
        assert attr.domain == 'POINT' and 0 <= pressure.min() < pressure.max() <= 1
        assert any(n.type == 'ATTRIBUTE' and n.attribute_name == attr.name
                   for n in ob.material_slots[0].material.node_tree.nodes)
        data['attr_V526_Pressure'] = pressure
    register(prefix, data)
    return dict(
        prefix=prefix, object=ob.name, mesh=me.name, vertices=len(basis),
        slots=slots(ob), key=sh.name, relative=sh.relative_key.name, value=sh.value,
        changed=int(np.count_nonzero(changes)), max_mm=round(float(changes.max()) * 1000, 6),
        pressure='attr_V526_Pressure' if attr else None,
        inherited=[k.name for k in keys.key_blocks if k not in (sh, sh.relative_key) and k.value and not k.mute],
        reference='RH21.' + code, basis_sha256=digest(basis.tobytes()))


def seams(scene):
    links = {}
    for code in ('0937', '0938', '0939', '0940', '0943', '0974'):
        ob = item(scene, code)
        links[code] = []
        for m in ob.modifiers:
            if m.type != 'NODES' or not m.name.startswith('50') or not m.node_group:
                continue
            for node in m.node_group.nodes:
                for pin in node.inputs:
                    if pin.type == 'OBJECT' and pin.default_value:
                        dest = pin.default_value
                        if not opt.draft:
                            assert scene.objects.get(dest.name) == dest, (scene.name, code, dest.name)
                        links[code].append(dest.name)
    return links


meta = json.loads(build.read_bytes())
blend_sha = digest(blend.read_bytes())
assert blend_sha == meta['sha256'], 'build.json does not match the Blender file'
bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False)
default = C.scene['trial']
scenes = {s['trial']: s for s in B.scenes}
assert {k: s.name for k, s in scenes.items()} == meta['scenes']
targets = ['RK1', 'RK2', 'RK3', 'RP1', 'RP2', 'RP3']
if not opt.draft:
    assert len(scenes) == 24 and set(targets) <= scenes.keys()
    assert meta['pick'] == 'K3'
records, panels, shapes, links = {}, {}, {}, {}
for code in targets:
    if opt.draft and code not in scenes:
        continue
    scene = scenes[code]
    C.window.scene = scene
    scene.frame_set(1)
    C.view_layer.update()
    arm, = [o for o in scene.objects if o.type == 'ARMATURE']
    assert len(arm.data.bones) == 156
    panels[code] = {p: accessory(scene, p, arm) for p in ['Metal', 'Seat', '0948', '0949', '0950']}
    if code in ('RP2', 'RP3'):
        shapes[code] = {p: corrective(scene, p) for p in ('0972', 'Dress', '0937', '0940')}
        links[code] = seams(scene)
    print('OK', code, {p: v['vertices'] for p, v in panels[code].items()}, flush=True)
assert panels
if not opt.draft:
    assert len(panels) == 6 and len(shapes) == 2
    assert np.array_equal(records['RP2_0972_delta'], records['RP3_0972_delta'])
    for code in ('0937', '0940', 'Dress'):
        assert not np.array_equal(records['RP2_' + code + '_delta'], records['RP3_' + code + '_delta'])


def compare_arrays():
    with np.load(npz, allow_pickle=False) as stored:
        assert len(stored.files) == len(records) and set(stored.files) == set(records)
        for key, expected in records.items():
            actual = stored[key]
            assert actual.dtype == expected.dtype and np.array_equal(actual, expected), key


if not opt.verify:
    out = io.BytesIO()
    np.savez_compressed(out, **records)
    npz.write_bytes(out.getvalue())
compare_arrays()
report = dict(
    version='V52.6', parent=meta['source'], blend=blend_sha, scenes=meta['scenes'], default=default,
    body='G0', collar='G2', material='V52.3 satin', bones=156, pick=meta['pick'], scales=meta['scales'],
    frame=1, poses_exported=['R'], panels=panels, corrections=shapes, seam_targets=links,
    rest=dict(name=npz.name, sha256=digest(npz.read_bytes()), arrays=len(records)),
    coordinates='Blender 物体局部空间，单位米，索引从 0 起。原始网格取自修改器前，未烘焙姿态。',
    schema={
        'path': 'NPZ 键为 prefix + 下划线 + 字段。各面板独立，使用 numpy.load(..., allow_pickle=False) 读取。',
        'vertices': 'position 为顶点坐标。edges 为顶点对。loops、loop_edges 按面角索引指向顶点、边。',
        'polygons': 'poly_start 与 poly_length 定义原始多边形的面角段。material_index、smooth 按原始面排列。',
        'faces': 'faces 是三角形顶点。tri_loops 是对应面角，tri_poly 指向原始面。parts 按三角形排列。',
        'attributes': 'attr_ 前缀保留用户属性及锐边、锐面、自定义法线。UV 数组与解码后的 corner_normal 按面角排列。省略临时选择标志。',
        'weights': 'weights 为所有顶点组的稠密矩阵，列顺序见 groups。skin 给出骨骼对应列。',
        'corrections': 'P2 与 P3 的 delta 分别相对 RH21 同拓扑 Basis，保留原有激活键。二者互斥，不能叠加。P3 三件衣物另有逐点 V526_Pressure 着色遮罩。',
        'metal': 'Metal 接续 H2.1 拓扑。H0_source、H0_copy 成对记录 0957 原版带环到 Metal 的顶点来源。各版本已调整宽度与深度。',
        'mount': 'Seat 为新增双侧贴片、短铆柱、后托梁和中央柱。MountPart 取 1 至 4。沿用金属凹线、浅金材质，无 UV，按 V36-Rigid-Chest 刚性绑定。K 与 P 两组的底座拓扑不同。',
        'ribbons': '0948、0949 白带与 0950 浅蓝飘带恢复 RH0 的原始网格、PMX_UV、蒙皮和材质。position 保留原始网格，实际适配后的静止坐标使用 basis。delta_H0 为相对 RH0 的 Basis 差分，不可在 basis 上重复叠加。V52.5 新版丝带的顶点序号、H0_Atlas、H0_Mask 和 524_Anchor 等映射不适用。'},
    protection='保留 0937 至 0940 与 0943、0974 的缝合关系。修改共用对象与材质前先复制数据。材质节点、贴图、骨架与几何节点依赖保留在原工程。',
    old_cache_valid=False, dynamics=False,
    transfer='仅供第 1 帧静态造型交接。承托、压褶与遮罩为建模效果。A、U 含姿态适配，不能直接由此文件恢复。运动前需重建接触、约束与动作缓存。',
    release={'M': 'static candidates', 'C': 'see separate static audit', 'R': 'not exported'})
if opt.verify:
    assert report == json.loads(handoff.read_bytes()), 'metadata mismatch'
else:
    handoff.write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
assert json.loads(handoff.read_bytes())['blend'] == blend_sha
print('VERIFIED' if opt.verify else 'EXPORTED', len(panels), 'versions', len(records), 'arrays',
      npz.stat().st_size, 'bytes', 'blend', blend_sha, flush=True)

