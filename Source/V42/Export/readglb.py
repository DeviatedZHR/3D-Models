import bpy,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
result=bpy.ops.import_scene.gltf(filepath=str(D/'Keystone42.glb'),import_pack_images=False,merge_vertices=False,import_shading='NORMALS',bone_heuristic='BLENDER',import_merge_material_slots=False)
print(result,flush=True)
print('imported meshes',[(o.name,len(o.data.vertices),len(o.data.loop_triangles),len(o.data.materials))for o in s.objects if o.type=='MESH']);meshes=[o for o in s.objects if o.type=='MESH'and len(o.data.materials)>0]
rigs=[o for o in s.objects if o.type=='ARMATURE']
j=dict(source='Keystone42.glb',application=bpy.app.version_string,armatures=len(rigs),bones=sum(len(o.data.bones) for o in rigs),mesh=len(meshes),triangles=sum(len(o.data.loop_triangles)for o in meshes),vertices=sum(len(o.data.vertices)for o in meshes),materials=len(bpy.data.materials),actions=[a.name for a in bpy.data.actions],slots=sum(len(o.data.materials)for o in meshes))
print(j,flush=True)
r=rigs[0]
j['root']={}
for q in [0,1,17,18,31,32,39,125,164,165]:
 s.frame_set(q);dg=bpy.context.evaluated_depsgraph_get()
 e=r.evaluated_get(dg)
 j['root'][q]=[(e.matrix_world@e.pose.bones[k].matrix).translation[:]for k in ['Root','DEF-Wrist.L','DEF-Wrist.R','DEF-Head']]
print(j['root'][31])
(D/'glb_import.json').write_text(json.dumps(j,indent=1),'utf8')

