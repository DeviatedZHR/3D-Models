"""Reopen V52.6, check frame 1 and record or verify a portable audit.

blender -b --factory-startup --disable-autoexec --offline-mode -t 6 --python-exit-code 1 -P Tools/check.py
... -P Tools/check.py -- --verify


Only the Blender file and (in verify mode) its report are needed. The reference
digests are from the six V52.5 controls and nine size rendering scenes (5.3.1).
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
SOURCE = "3df329dc80f52b976a2628d7eeb7798d9818ffa48bf31cb3d7733e96db3a26be"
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
            p3=scene['trial'].endswith('P3')
            assert "V52.3 · 钴蓝 / 细缎折边 · G2" in mat.name
            if p3:assert "V526_Pressure" in o.data.attributes
            nt = mat.node_tree
            assert (len(nt.nodes),len(nt.links)) == ((49,63) if p3 else (45,59))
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
CONTROLS={
 "RH0": "a40896532a2f130e92bb3f48d00615f1e6b8812e385220b3e96956237da8446b",
 "RH21": "25b68902efa2368bd187407e40028f7ff1541c9dde0dbcc13f04ce2731036070",
 "RK1": "41e98ce9927f7061d091abe5565070b76a28f3b69e58bb3314536d8e86f06421",
 "RK2": "0a31be6f2735a22ce885817f285b5fe930a5d35f377164ff950e4dc3df7b8f70",
 "RK3": "43dcca81e2c1d468effe6e58d4b9623d215c8e6fafb7746234fb0f06f8ceaf32",
 "AH0": "6ec58a780ca3b347d13715620feff7fb0e148cf7dcb6449672de9a44a2f38700",
 "AH21": "0a3b324716b24a52369ef58be3599851ef8ea50cce4db634f6b9c50de2d93956",
 "AK1": "4a7eccb061784c77043780b5b32b0adf85483a06842510d5ac1d24b93c23ea24",
 "AK2": "6904f3c5aa08daaddde7208a3667b82307074d364c1aea6e552e9af626c1b836",
 "AK3": "549790854590ad3d8eaea4d148755ae9d936ef2c028f8af86534aedd5324c96d",
 "UH0": "07a0c55d1e3ac0837860df7571c8c105e56c0d2cc90317622cfe618d24ded90a",
 "UH21": "6742877e51d1160270ada4ed2a8637cd0b093903b53cf0e7aa3c00cd85a28c9f",
 "UK1": "65fb1428765d44df069d3bbfb105eabdde4f975a14397656c00ad1222125e21a",
 "UK2": "c6fee933b22e891097a20093c4673fae75e93cbe0f688410dae31ce36d73456f",
 "UK3": "8e5dd4bb8ed6cec2972812cd1b7af07d558859a99db343b2e222651605e0460b"
}
TRIALS={p+h for p in 'RAU' for h in ('H0','H21','K1','K2','K3','P1','P2','P3')}
def panels(m):
 trees={};faces={};hits={}
 for n in ['0972','Dress','0937','0940']:
  p,f=m[n]; q=p[f].mean(1)*[1000,-1000,1000]
  take=(abs(q[:,0])<110)&(q[:,1]>0)&(q[:,2]>1210)&(q[:,2]<1380)
  faces[n]=np.where(take)[0]
  trees[n]=BVHTree.FromPolygons(p.tolist(),f[take].tolist(),all_triangles=True)
 for a,b in itertools.combinations(trees,2):
  pairs=trees[a].overlap(trees[b])
  if pairs:hits[a+'/'+b]=sorted([[int(faces[a][i]),int(faces[b][j])]for i,j in pairs])
 return hits

def fabric(sc,old):
 def ob(s,n):return next(o for o in s.objects if o.type=='MESH' and getid(o)==n)
 out={}
 for n in sorted(RIBBONS):
  m=ob(sc,n).data;h=ob(old,n).data
  assert list(m.materials)==list(h.materials)
  def topology(t):
   digest=hashlib.sha256()
   for a in (np.array([l.vertex_index for l in t.loops],'i'),np.array([(p.loop_total,p.material_index) for p in t.polygons],'i')):
    digest.update(a.tobytes())
   for uv in t.uv_layers:
    digest.update(uv.name.encode())
    digest.update(np.array([d.uv[:]for d in uv.data],'f').tobytes())
   return digest.hexdigest()
  assert topology(m)==topology(h) and len(h.uv_layers)>0
  a,b=[np.asarray([v.co[:]for v in (mesh.shape_keys.reference_key.data if mesh.shape_keys else mesh.vertices)])*1000 for mesh in [m,h]]
  z=1255 if n=='0950' else 1230
  err=np.linalg.norm(a-b,axis=1)
  assert np.max(err[b[:,2]<z])<0.006
  out[n]=dict(mesh_uv=topology(m),materials=[mat.name for mat in m.materials],uv=[u.name for u in m.uv_layers],count=len(a),affected_over_01mm=int((err>.1).sum()),max_shift_mm=round(float(np.max(err)),5))
 return out

def run():
 target=D/'Blender/V52.6-基石少女.blend';record=D/'Audit/check.json'
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
 assert not B.libraries
 packed=sorted(i.name for i in B.images if i.packed_file)
 missing=[i.name for i in B.images if i.users and i.source=='FILE' and not i.packed_file]
 assert not missing,missing
 scenes={s['trial']:s for s in B.scenes};assert set(scenes)==TRIALS and len(B.scenes)==24
 stats={};props={};base={}
 for k,s in sorted(scenes.items()):
  old=k.endswith('H0');new=k[1]!='H';pose=k[0]
  m=meshdata(s);inspect_links(s)
  metal=OLD_METAL if old else ({'Metal','Seat'} if new else {'Metal'})
  assert RIBBONS | metal <= m.keys()
  shared=set(m)-RIBBONS-metal
  assert len(shared)==120
  common=fingerprint(m,shared-{'0972','Dress','0937','0940','0974','0943'})
  geometry=fingerprint(m,m)
  if k in CONTROLS:assert geometry==CONTROLS[k],k
  width=old_width(m['0957']) if old else float(np.ptp(m['Metal'][0][:,0])*1e3)
  assert abs(width-WIDTH*({'K1':.90,'K2':.86}.get(k[1:],.82)if new else 1))<TOL_MM,(k,width)
  panel=panels(m)
  if old:base[pose]=(common,panel)
  assert (common,panel)==base[pose],(k,common,panel)
  stats[k]=dict(geometry=geometry,common=common,width_mm=round(width,5),meshes=len(m),panel_overlap=panel,**contacts(m,metal))
  print(k,len(m),stats[k]['hits'],sum(len(v)for v in panel.values()),flush=True)
  if not old:assert not stats[k]['hits']
  if new:props[k]=fabric(s,scenes[pose+'H0'])
 res=dict(source=SOURCE,blend=hashlib.sha256(target.read_bytes()).hexdigest(),frame=1,packed=packed,external_images=missing,
  method='F1 evaluated meshes and triangle indices. BVH ribbons and hardware against rest. Metal assembly joins excluded. Nonadjacent ribbon self-test. Shared corners filtered at 0.002 mm. Panel pairs separately checked on front faces selected by triangle centroids |x|<110, forward>0, 1210<z<1380 mm. Exact panel pairs compared to H0.',restored=props,stats=stats)
 if '--verify'in sys.argv:assert res==json.loads(record.read_bytes())
 else:record.write_text(json.dumps(res,ensure_ascii=False,indent=2),'utf8')
 print('OK',target,len(packed),flush=True)
if __name__=='__main__':run()
