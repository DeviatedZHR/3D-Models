"""Reopen V52.5, check frame 1 and record or verify a portable audit.

blender -b --factory-startup --disable-autoexec --offline-mode -t 6 --python-exit-code 1 -P Tools/check.py
... -P Tools/check.py -- --verify
... -P Tools/check.py -- --draft trial [--verify]

Only the Blender file and (in verify mode) its report are needed. The reference
digests were measured directly from V52.3 scenes 04 and 16 with Blender 5.3.1.
No scene is saved and no previously simulated garment data are read.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
D = Path(__file__).resolve().parents[1]
B, C = bpy.data, bpy.context
SOURCE = "0d49a0da8cceae3657826435d9d63300537287fb01cfd8ba65aa08b1d969cb98"
G2 = {
    "A": "6ec58a780ca3b347d13715620feff7fb0e148cf7dcb6449672de9a44a2f38700",
    "R": "a40896532a2f130e92bb3f48d00615f1e6b8812e385220b3e96956237da8446b",
}
SHARED = {
    "A": "943005fc4126c23b3adfda5bcb4e76a1a7801010ce19d9c4786e1d360d4f85ae",
    "R": "8fbc1cb0b8f49fa891a0b1cddeaf22590f411287597dc8fa1081b190e351b891",
}
ROLL = "a0343ab5beb5fc891671b9398877b81b7fa4f8ff18c7b49b9ef3d0915a70087c"
RIBBONS = {"0948", "0949", "0950"}
OLD_METAL = {"0957", "0969", "0970"}
WIDTH = 156.36099129915237
TOL_MM = 0.01
SAMPLES = 5
TRIALS = {p + h for p in "AR" for h in ["H0"] + [
    f"H{i}T{j}" for i in range(1, 4) for j in range(1, 4)]}
SEAMS = sorted([[f"{i:04d}", "0943"] for i in range(937, 941)] +
               [["0974", f"{i:04d}"] for i in range(937, 941)])


def getid(o):
    for tag in ("id524", "id523"):
        if tag in o:
            return str(o[tag])
    if "Game_" in o.name:
        return o.name[-4:]
    if o.name.endswith("_Clay"):
        return "0972"
    if o.name.endswith("_Dress"):
        return "Dress"
    return o.name.replace("V521_", "")


def meshdata(scene):
    C.window.scene = scene
    scene.frame_set(1)
    C.view_layer.update()
    dg = C.evaluated_depsgraph_get()
    meshes = {}
    for o in scene.objects:
        if o.type != "MESH":
            continue
        n = getid(o)
        assert n not in meshes, (scene.name, o.name, n, "duplicate id")
        e = o.evaluated_get(dg)
        m, w = e.data, np.asarray(e.matrix_world)
        x = np.empty((len(m.vertices), 3), "<f4")
        m.vertices.foreach_get("co", x.ravel())
        p = x.astype(float) @ w[:3, :3].T + w[:3, 3]
        assert len(p) and np.isfinite(p).all(), (scene.name, n)
        m.calc_loop_triangles()
        f = np.empty((len(m.loop_triangles), 3), "<i4")
        m.loop_triangles.foreach_get("vertices", f.ravel())
        meshes[n] = (p, f)
    return meshes


def fingerprint(meshes, ids):
    # Preserve the V52.3 audit format, including units, sort order and dtypes.
    h = hashlib.sha256()
    for n in sorted(ids):
        p, f = meshes[n]
        h.update(n.encode())
        h.update(np.asarray(p, "<f4").tobytes())
        h.update(np.asarray(f, "<i4").tobytes())
    return h.hexdigest()


def inspect_links(scene):
    rigs = [o for o in scene.objects if o.type == "ARMATURE"]
    assert len(rigs) == 1 and len(rigs[0].data.bones) == 156, scene.name
    seams = []
    for o in scene.objects:
        if o.type != "MESH":
            continue
        if getid(o) == "0937":
            attr = o.data.attributes["V523_Roll"]
            data = np.empty((len(attr.data), 3), "<f4")
            attr.data.foreach_get("vector", data.ravel())
            assert hashlib.sha256(data.tobytes()).hexdigest() == ROLL, scene.name
            mat = o.material_slots[0].material
            assert mat.name == "V52.3 · 钴蓝 / 细缎折边 · G2", mat.name
            nt = mat.node_tree
            assert len(nt.nodes) == 45 and len(nt.links) == 59
            assert any(n.type == "ATTRIBUTE" and n.attribute_name == "V523_Roll"
                       for n in nt.nodes)
        for md in o.modifiers:
            if not md.show_render:
                continue
            if md.type == "ARMATURE" and md.object:
                assert md.object == rigs[0], (scene.name, o.name, md.object.name)
            if md.type != "NODES" or not md.node_group or not md.name.startswith("50"):
                continue
            for node in md.node_group.nodes:
                for pin in node.inputs:
                    if pin.type != "OBJECT" or not pin.default_value:
                        continue
                    other = pin.default_value
                    if other.type == "MESH":
                        assert other.name in scene.objects, (scene.name, o.name, other.name)
                        seams.append([getid(o), getid(other)])
    assert sorted(seams) == SEAMS, (scene.name, seams)


def old_width(mesh):
    # The separate left ear in 0957 extends beyond the left wing. Measure the
    # welded connected component containing the rightmost vertex, as in V52.3.
    p, f = mesh
    mm = p * 1000.
    labels = list(map(tuple, mm.round(3)))
    graph = {}
    for a, b in zip(f.ravel(), np.roll(f, -1, axis=1).ravel()):
        graph.setdefault(labels[a], set()).add(labels[b])
        graph.setdefault(labels[b], set()).add(labels[a])
    stack, visited = [labels[mm[:, 0].argmax()]], set()
    while stack:
        a = stack.pop()
        if a in visited:
            continue
        visited.add(a)
        stack.extend(graph[a] - visited)
    return float(np.ptp(mm[[v in visited for v in labels], 0]))


def contacts(meshes, metal):
    group_names = ["ribbon_self", "ribbon_ribbon", "ribbon_metal",
                   "ribbon_rest", "metal_rest"]
    checked = dict.fromkeys(group_names, 0)
    count = checked.copy()
    raw, hits, samples = {}, {}, {}
    trees = {}
    bounds = {n: (p.min(0), p.max(0)) for n, (p, _) in meshes.items()}

    def tree(n):
        if n not in trees:
            p, f = meshes[n]
            trees[n] = BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)
        return trees[n]

    for i, j in itertools.combinations_with_replacement(sorted(meshes), 2):
        ri, rj = i in RIBBONS, j in RIBBONS
        mi, mj = i in metal, j in metal
        if ri and rj:
            group = "ribbon_self" if i == j else "ribbon_ribbon"
        elif ri or rj:
            group = "ribbon_metal" if mi or mj else "ribbon_rest"
        elif mi != mj:
            group = "metal_rest"
        else:
            continue  # Old-unchanged pairs and assembled metal/metal parts.
        checked[group] += 1
        if np.any(bounds[i][1] < bounds[j][0]) or np.any(bounds[j][1] < bounds[i][0]):
            continue
        pairs = tree(i).overlap(tree(j))
        if not pairs:
            continue
        p, f = meshes[i]
        q, g = meshes[j]
        ids = np.asarray(pairs, dtype=np.int32)
        if i == j:
            ids = ids[ids[:, 0] < ids[:, 1]]
            a, b = f[ids[:, 0]], f[ids[:, 1]]
            ids = ids[~(a[:, :, None] == b[:, None, :]).any((1, 2))]
        if not len(ids):
            continue
        name = i + "/" + j
        raw[name] = len(ids)
        a = p[f[ids[:, 0]]]
        b = q[g[ids[:, 1]]]
        d = a[:, :, None, :] - b[:, None, :, :]
        ids = ids[(d*d).sum(3).min((1, 2)) > 4e-12]
        if not len(ids):
            continue
        count[group] += len(ids)
        hits[name] = len(ids)
        # Triangle numbers and overlapping AABB centre help locate the issue.
        examples = []
        for x, y in sorted(ids.tolist())[:SAMPLES]:
            a, b = p[f[x]], q[g[y]]
            center = (np.maximum(a.min(0), b.min(0)) + np.minimum(a.max(0), b.max(0))) * 500
            examples.append([x, y, center.round(3).tolist()])
        samples[name] = examples
    return dict(checked=sum(checked.values()), checked_by_group=checked,
                raw_overlap=raw, hits=hits, hits_by_group=count, examples=samples)




TRIALS={p+h for p in 'RAU' for h in ('H0','H2','H21')}
H2={"A":"4b8993f27812c35a55bdbd57a397db329fa484d5d3564609d81e63223754f107","R":"f282533fb16b78d8194f0ee6a6e526f3b1e6055e758cca37bc2985cbbe841787"}
def run():
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 target=next((D/'Blender').glob('*.blend'))
 record=D/'Audit/check.json'
 if '--draft'in args:
  name=args[args.index('--draft')+1]
  target=D/'Temp'/(name+'.blend');record=D/'Temp'/(name+'-check.json')
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
 assert not B.libraries
 packed=sorted(i.name for i in B.images if i.packed_file)
 missing=[i.name for i in B.images if i.users and i.source=='FILE' and not i.packed_file]
 assert not missing,missing
 scenes={s['trial']:s for s in B.scenes};assert set(scenes)==TRIALS and len(B.scenes)==9
 stats={};props={}
 for key,scene in sorted(scenes.items()):
  old=key.endswith('H0');new=key.endswith('21');pose=key[0]
  mesh=meshdata(scene)
  inspect_links(scene)
  metal=OLD_METAL if old else {'Metal'}
  assert RIBBONS | metal <= mesh.keys()
  shared=set(mesh)-RIBBONS-metal
  assert len(shared)==120
  unchanged=fingerprint(mesh,shared)
  geometry=fingerprint(mesh,mesh)
  if pose!='U':
   assert unchanged==SHARED[pose],(key,unchanged)
   if old:assert geometry==G2[pose]
   elif not new:assert geometry==H2[pose]
  width=old_width(mesh['0957']) if old else float(np.ptp(mesh['Metal'][0][:,0])*1e3)
  assert abs(width-WIDTH)<TOL_MM,(key,width)
  stats[key]=dict(geometry=geometry,shared=unchanged,width_mm=round(width,5),meshes=len(mesh),**contacts(mesh,metal))
  print(key,len(mesh),stats[key]['hits'],flush=True)
  if new:
   o=next(o for o in scene.objects if getid(o)=='Metal')
   h=next(o for o in scenes[pose+'H0'].objects if getid(o)=='0957')
   m=o.data
   it=np.asarray(m['H0_source']);jt=np.asarray(m['H0_copy'])
   a=np.array([v.co[:] for v in h.data.vertices])[it]
   b=np.array([v.co[:] for v in m.vertices])[jt]
   err=np.max(np.abs((b-a)*1000-[0,-4,0]))
   assert err<.0001 and m.materials[0]==h.data.materials[0]
   lut=dict(zip(jt,it))
   def corners(mesh,indices):
    uv=mesh.uv_layers['PMX_UV']
    return sorted((int(indices[l.vertex_index]),tuple(uv.data[l.index].uv))for l in mesh.loops if l.vertex_index in indices)
   assert corners(m,lut)==corners(h.data,{n:n for n in it})
   for ob in scene.objects:
    if getid(ob) not in RIBBONS:continue
    assert 'H0_Atlas'in ob.data.uv_layers and 'H0_Mask'in ob.data.attributes
    assert any(n.type=='TEX_IMAGE' and n.image.name.endswith('Material_upper_body') for n in ob.data.materials[0].node_tree.nodes)
   props[key]=dict(arch_vertices=len(it),offset_mm=[0,-4,0],max_error_mm=round(float(err),7),original_uv=True,metal=m.materials[0].name)
   if not '--draft'in args:assert not stats[key]['hits']
 for p in 'RAU':assert len(set(stats[p+h]['shared'] for h in ['H0','H2','H21']))==1,p
 res=dict(source=SOURCE,blend=hashlib.sha256(target.read_bytes()).hexdigest(),frame=1,packed=packed,external_images=missing,
          method='Evaluated vertices and loop triangles. BVH pairs for ribbons and clasp against remaining geometry. Internal metal joins omitted. Self test skips adjacent triangles. 0.002 mm shared corner filter.',restored=props,stats=stats)
 if '--verify'in args:assert res==json.loads(record.read_bytes())
 else:record.write_text(json.dumps(res,ensure_ascii=False,indent=2),'utf8')
 print('OK',target,packed,flush=True)
if __name__=='__main__':run()

