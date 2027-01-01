import numpy as np,bpy,math,sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1];data=np.load(root/'Temp/hip.npz');p=data['v'];f=data['f'];K=int(data['k'])
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.refresh_devices()
for d in prefs.devices:d.use=d.type=='CUDA'
S.cycles.device='GPU' if any(d.use for d in prefs.devices) else 'CPU';S.cycles.samples=5;S.cycles.use_denoising=True
S.cycles.max_bounces=2;S.cycles.diffuse_bounces=1
S.world=bpy.data.worlds.new('Studio');S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.38,.43,.50,1)
S.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.15
S.render.resolution_x=2240;S.render.resolution_y=465;S.render.resolution_percentage=100
cd=bpy.data.cameras.new('Front');cd.type='ORTHO';cd.ortho_scale=2.10;c=bpy.data.objects.new('Front',cd);S.collection.objects.link(c);S.camera=c
c.location=(0,-2.,0);c.rotation_euler=(np.pi/2,0,0)
def lamp(x,y,z,w):
 l=bpy.data.lights.new('Sun','SUN');l.energy=w;l.angle=.22
 o=bpy.data.objects.new('Sun',l);S.collection.objects.link(o);o.rotation_euler=Vector((-x,-y,-z)).to_track_quat('-Z','Y').to_euler()
lamp(-.77,-.77,1.,3.9);lamp(1.,1.,1.,2.8)
m=bpy.data.materials.new('Matte');m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(.47,.56,.67,1);n.inputs['Roughness'].default_value=.68
sel=(np.abs(p[f,:,][:,:,0])<170).all(1)&(p[f][:,:,2]>750).any(1)&(p[f][:,:,2]<1095).any(1)
M=bpy.data.meshes.new('surface');M.from_pydata(((p-[0,0,935])*.001).tolist(),[],f[sel].tolist());M.materials.append(m);M.polygons.foreach_set('use_smooth',np.full(sel.sum(),True,bool));M.update()
for j in range(5):
 o=bpy.data.objects.new('pose',M);S.collection.objects.link(o);o.location.x=(j-2)*.42;o.rotation_euler.z=j*np.pi/4
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGB';S.render.filepath=str(root/'Temp'/('hip'+sys.argv[-1]+'.png'))
bpy.ops.render.render(write_still=True)

