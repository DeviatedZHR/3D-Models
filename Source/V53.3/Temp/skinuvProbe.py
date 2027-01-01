import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path("Temp/testM1.blend").resolve()))
sc=bpy.context.scene
sc.frame_set(171)
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=2
sc.cycles.use_denoising=False
sc.render.resolution_percentage=100
sc.render.resolution_x=64;sc.render.resolution_y=64
cam=bpy.data.objects.new('probe',bpy.data.cameras.new('probe'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=.8
cam.location=(0,-3,1.1);cam.rotation_euler=(1.5707963,0,0)
sc.render.filepath=str(Path('Temp/skinuvProbe.png').resolve())
sc.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
img=bpy.data.images.load(sc.render.filepath)
cols=np.array(img.pixels[:]).reshape(64,64,4)
print('CHECK',np.min(cols),np.max(cols),np.mean(cols),(np.min(cols[:,:,[0,2]],axis=2)>.95).sum(),((cols[:,:,0]>.95)&(cols[:,:,1]<.05)&(cols[:,:,2]>.95)).sum())

