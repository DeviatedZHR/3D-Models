import bpy,sys,bmesh,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'fit.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);s.render.engine='CYCLES';s.cycles.samples=2;s.cycles.use_denoising=False
bpy.ops.object.select_all(action='DESELECT')
for nm,i,k,n in [('Iris',10,1,512),('FaceNeutral',10,0,1024),('HairSample',538,0,512)]:
 o=s.objects['Game_%04d'%i];m=o.data.materials[k].copy()
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());u=bpy.data.meshes.new_from_object(e);bm=bmesh.new();bm.from_mesh(u)
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=k or (nm=='Iris' and f.calc_center_median().x<0)],context='FACES')
 for f in bm.faces:f.material_index=0
 bm.to_mesh(u);bm.free();u.materials.clear();u.materials.append(m)
 q=bpy.data.objects.new('Target',u);s.collection.objects.link(q);bpy.context.view_layer.objects.active=q;q.select_set(True)
 im=bpy.data.images.new(nm,n,n,alpha=False,float_buffer=False);im.colorspace_settings.name='sRGB'
 tr=m.node_tree;nd=tr.nodes.new('ShaderNodeTexImage');nd.image=im
 for a in tr.nodes:a.select=a==nd
 tr.nodes.active=nd
 bpy.ops.object.bake(type='EMIT',margin=12,use_clear=True)
 im.filepath_raw=str(p/'unity/Textures'/(nm+'.png'));im.file_format='PNG';im.save()
 print('written',nm,flush=True);bpy.data.objects.remove(q,do_unlink=True)

