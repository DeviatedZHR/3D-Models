"""Export raw V52.7 rest meshes, per-loop UVs, skin and local corrective deltas.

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
    blend = D / 'Blender/V52.7-基石少女.blend'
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
    if a.data_type=='FLOAT_COLOR':return read(a.data,'color',4,'<f4')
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
    ref = item(scenes['RH21' if code == 'Metal' else 'RH0'], code) if code not in ('Seat','Metal','Pin') else None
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
    elif code == 'Pin':
        assert names == ['V36-Rigid-Chest'] and 'uv_PMX_UV' in data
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
        origin=('RH21.Metal' if code == 'Metal' else 'V52.7' if code in ('Seat','Pin') else 'RH0.' + code),
        source=ob.get('Source', ob.get('source_ids', '')), vertices=len(me.vertices), edges=len(me.edges),
        loops=len(me.loops), polygons=len(me.polygons), triangles=len(me.loop_triangles),
        groups=names, skin=skin, attributes=attrs, shape_keys=keys,
        uv_layers=[dict(name=u.name, key='uv_' + u.name, render=u.active_render) for u in me.uv_layers],
        matrix_world=np.asarray(ob.matrix_world).tolist(),
        modifiers=[dict(name=m.name, type=m.type, render=m.show_render) for m in ob.modifiers])


bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
scenes={s['trial']:s for s in B.scenes}
doc=json.loads(build.read_bytes());records={};panels={}
assert doc['sha256']==digest(blend.read_bytes())
for h in ('P2','Q1','Q2','Q3','R1','R2','R3'):
    sc=scenes['R'+h];C.window.scene=sc;C.view_layer.update()
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    panels[h]={n:accessory(sc,n,arm)for n in ['Metal','Seat','0948','0949','0950']+(['Pin']if h.startswith('R')else [])}
    for code in ['0972','0937','0940','Dress']:
        ob=item(sc,code)
        keys=ob.data.shape_keys
        prefix=sc['trial']+'_'+code
        data={'basis':basis_of(ob.data)}
        params={}
        for sk in keys.key_blocks[1:]:
            data['delta_'+sk.name]=coords(sk.data)-coords(sk.relative_key.data)
            params[sk.name]=[sk.relative_key.name,sk.value,sk.mute]
        register(prefix,data)
        panels[h][code]=dict(prefix=prefix,key_relative_value_mute=params)
info=dict(version='V52.7',parent=doc['source'],blend=doc['sha256'],scenes=doc['scenes'],default='RR2',pick='Q2',bones=156,coords='单位米。R 垂臂场景，原始局部空间，未应用修改器。索引从 0 起。',panels=panels,
notes=['NPZ 主键使用 prefix + 下划线 + 字段。三条丝带使用 basis 与各键形态。','Metal 使用 PMX_UV 及面角颜色 attr_V527_Alloy。H0_copy 是 Metal 内的原环顶点索引，H0_source 为其来源。R 组另有 Pin。','Q 形态键在 V526_P2 基础上叠加。人体与三层衣物的 basis 与 delta 使用原工程顺序，完整骨骼和材质网络以 Blender 为准。','静态评审，未发布运行版，不能沿用动作缓存。'],old_cache_valid=False,arrays=len(records))
if opt.verify:
    with np.load(npz,allow_pickle=False)as d:
        assert set(d.files)==set(records)
        for name,arr in records.items():assert np.array_equal(arr,d[name]),name
else:np.savez_compressed(npz,**records)
info['rest_sha256']=digest(npz.read_bytes())
if opt.verify:assert info==json.loads(handoff.read_bytes())
else:handoff.write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf-8')
print('mapping',len(records),npz.stat().st_size)
