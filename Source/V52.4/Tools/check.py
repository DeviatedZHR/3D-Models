"""Reopen V52.4, check frame 1 and record or verify a portable audit.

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
SOURCE = "077b52fd241f49657aede7b87209242012f9c06b272c157a09b21205cb75546d"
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


def check_scene(scene, key):
    mesh = meshdata(scene)
    inspect_links(scene)
    h0 = key.endswith("H0")
    metal = OLD_METAL if h0 else {n for n in mesh if n.startswith("Metal")}
    assert RIBBONS | metal <= mesh.keys() and (h0 or "Metal" in metal), (key, metal)
    shared = set(mesh) - RIBBONS - metal
    unchanged = fingerprint(mesh, shared)
    full = fingerprint(mesh, mesh)
    assert len(shared) == 120 and unchanged == SHARED[key[0]], (key, len(shared), unchanged)
    if h0:
        assert full == G2[key[0]], (key, full)
        width = old_width(mesh["0957"])
    else:
        width = float(np.ptp(mesh["Metal"][0][:, 0]) * 1000)
    assert abs(width - WIDTH) <= TOL_MM, (key, width, WIDTH)
    return dict(meshes=len(mesh), geometry=full, shared=unchanged,
                ribbons=fingerprint(mesh, RIBBONS), metal=fingerprint(mesh, metal),
                width_mm=round(width, 6), **contacts(mesh, metal))


def audit(target, draft):
    blend = hashlib.sha256(target.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(target), load_ui=False, use_scripts=False)
    assert not B.libraries
    outside = [i.name for i in B.images if i.users and i.source == "FILE" and not i.packed_file]
    assert draft or not outside, outside
    scenes = {s["trial"]: s.name for s in B.scenes if "trial" in s and s["trial"] in TRIALS}
    assert scenes and (draft or (set(scenes) == TRIALS and len(B.scenes) == 20)), scenes
    stats, same_h, ribbons = {}, {}, {}
    for key in sorted(scenes):
        row = check_scene(B.scenes[scenes[key]], key)
        if not key.endswith("H0"):
            assert same_h.setdefault(key[:3], row["geometry"]) == row["geometry"], (key, "T geometry")
            ribbons.setdefault(key[0], set()).add(row["ribbons"])
        stats[key] = row
        print(key, row["width_mm"], "mm", row["checked"], "pairs", row["hits"], flush=True)
    if not draft:
        for pose in "AR":
            assert len({stats[f"{pose}H{i}T3"]["metal"] for i in (1, 2, 3)}) == 3
    return dict(blender=bpy.app.version_string, blend=blend, source=SOURCE,
                scenes=scenes, frame=1, packed=sorted(i.name for i in B.images if i.packed_file),
                distinct_ribbon_shapes={k: len(v) for k, v in ribbons.items()},
                external_images=outside, G2_full=G2, G2_shared_120=SHARED, G2_roll_attribute=ROLL,
                seams=SEAMS, bones=156, width_target_mm=WIDTH, tolerance_mm=TOL_MM,
                method=[
                    "World vertices (float32 m) and triangle indices (int32) in sorted ID order.",
                    "H0 uses the connected wing component of 0957. New trials use Metal X span.",
                    "Each pose keeps the original 120 meshes. T variants share the same geometry at fixed H.",
                    "Lapel check covers material name, node/link counts and V523_Roll attribute data.",
                    "BVH intersection counts are triangle pairs, not penetration depths or dynamic clearance.",
                    "Only ribbon and brooch pairs are tested. Metal-to-metal assembly is excluded.",
                    "Self tests exclude index adjacency. Filtered results also omit shared points within 0.002 mm.",
                    "Examples give triangle indices and midpoints of overlapping triangle bounds in mm.",
                ], stats=stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft")
    parser.add_argument("--verify", action="store_true")
    opt = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if opt.draft:
        assert re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", opt.draft)
        target = D / "Temp" / (opt.draft + ".blend")
        out = D / "Temp" / (opt.draft + "-check.json")
    else:
        target = D / "Blender" / "V52.4-基石少女.blend"
        out = D / "Audit" / "check.json"
    report = audit(target, bool(opt.draft))
    if opt.verify:
        prior = json.loads(out.read_bytes())
        for field in report:
            if field == "blender":
                continue
            if field == "stats":
                for key, row in report[field].items():
                    for k, value in row.items():
                        assert prior[field][key][k] == value, (key, k)
            assert prior[field] == report[field], field
    else:
        out.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", "utf8")
    print("Verified" if opt.verify else "Checked", len(report["scenes"]), "scenes.", out, flush=True)


if __name__ == "__main__":
    main()
