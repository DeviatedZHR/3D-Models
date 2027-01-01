"""Detail plates are double resolution direct orthographic crops, covering original rows 218..759."""
import bpy, math
from pathlib import Path
d=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(d/'Blender/V51.2-四组试衣.blend'),load_ui=False,use_scripts=False)
pref=bpy.context.preferences.addons['cycles'].preferences
backend='CPU'
for kind in ['OPTIX','CUDA']:
    try:
        pref.compute_device_type=kind;pref.refresh_devices()
        if any(x.type==kind for x in pref.devices):
            for x in pref.devices:x.use=x.type==kind
            backend=kind
            break
    except Exception:continue
for i,ang in [(0,35),(1,90),(0,0),(1,0),(0,-35),(0,90)]:
    sc=bpy.data.scenes[i];bpy.context.window.scene=sc
    for ob in sc.objects:
        if ob.type=='EMPTY':ob.rotation_euler.z=math.radians(-ang)
    sc.render.resolution_x=6528;sc.render.resolution_y=1084
    sc.camera.location.z=.876+(558.-489.)/600.
    assert abs(sc.camera.data.ortho_scale-5.44)<.00001
    sc.cycles.device='GPU' if backend!='CPU' else 'CPU'
    sc.cycles.samples=10
    sc.render.image_settings.file_format='WEBP'
    sc.render.image_settings.quality=97
    sc.render.filepath=str(d/'Review'/('detail-'+('coat' if i==0 else 'form')+'-'+str(ang)+'.webp'))
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True,scene=sc.name)

