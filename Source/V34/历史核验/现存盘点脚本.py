# -*- coding: utf-8 -*-
# 全量巡检工作副本 B1/A1 场景对象，输出 inventory.json（只读，不保存）
import bpy, json

out = {"scenes": []}

for sc in bpy.data.scenes:
    s = {"name": sc.name, "objects": []}
    for o in sc.objects:
        entry = {
            "name": o.name,
            "type": o.type,
            "hide_render": o.hide_render,
            "hide_viewport": o.hide_viewport,
            "collections": [c.name for c in o.users_collection],
            "parent": o.parent.name if o.parent else None,
            "parent_type": o.parent.type if o.parent else None,
            "modifiers": [m.type for m in o.modifiers],
        }
        arm = o.find_armature()
        entry["armature"] = arm.name if arm else None
        if o.type == 'MESH':
            me = o.data
            entry["data"] = {
                "verts": len(me.vertices),
                "polys": len(me.polygons),
                "slots": len(me.materials),
                "vgroups": len(me.vertices[0].groups) if me.vertices else 0,
                "vgroup_names": [g.name for g in o.vertex_groups],
                "shapekeys": len(me.shape_keys.key_blocks) if me.shape_keys else 0,
                "shapekey_names": [k.name for k in (me.shape_keys.key_blocks if me.shape_keys else [])],
                "uv_layers": [u.name for u in me.uv_layers],
                "color_attrs": [c.name for c in me.color_attributes],
                "materials": [m.name if m else None for m in me.materials],
                "data_block": me.name,
            }
        s["objects"].append(entry)
    out["scenes"].append(s)

out["meta"] = {
    "mesh_data_blocks": len(bpy.data.meshes),
    "armatures": [a.name for a in bpy.data.armatures],
    "materials": len(bpy.data.materials),
    "images": [{"name": i.name, "size": [i.size[0], i.size[1]], "packed": bool(i.packed_file)} for i in bpy.data.images],
}

dst = r"D:\model\V55-Delivery\Docs\inventory.json"
with open(dst, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("===INV_BEGIN===")
for sc in out["scenes"]:
    meshes = [o for o in sc["objects"] if o["type"] == 'MESH']
    print(sc["name"], "objects=", len(sc["objects"]), "meshes=", len(meshes))
print("meta:", out["meta"]["mesh_data_blocks"], "mesh blocks;", out["meta"]["materials"], "mats;", len(out["meta"]["images"]), "imgs")
print("===INV_END===")
