"""Blender 5.3, fixed camera and deterministic Cycles settings. Never saves project files."""
from pathlib import Path
import bpy,sys,math,numpy as np
root=Path(__file__).resolve().parents[1]
out=root/'Validation/Cycles'
out.mkdir(parents=True,exist_ok=True)
def run(version,role,frames):
    tag='游戏运行版' if role=='game' else '制作母版'
    if version=='source':p=next((root.parent/'V48').glob('*V48-'+tag+'.blend'))
    elif version=='edit':p=root/'Model/Blender'/(role+'.blend')
    else:p=root/'Temp/Blender'/(role+'-all.blend')
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01 · V','40 · V')))
    s.render.engine='CYCLES'
    s.cycles.device='CPU';s.cycles.samples=5;s.cycles.seed=49;s.cycles.use_animated_seed=False
    s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=10
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    s.render.film_transparent=True;s.render.resolution_x=540;s.render.resolution_y=654;s.render.resolution_percentage=100
    s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False
    s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
    s.render.threads_mode='FIXED';s.render.threads=4
    s.render.use_persistent_data=True
    cam=bpy.data.cameras.new('V49 verification');o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o)
    cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.sensor_height=32;cam.lens=32/.18/1.95;cam.clip_end=50
    for clip,f,i in frames:
        target=out/(version+'-'+role+'-'+str(f)+'.png')
        if target.is_file():continue
        s.frame_set(f);s.camera=o
        x,y=0.,0.
        if clip:
            xyz=np.fromfile(root/'Motion/Clips'/(clip+'.bin'),'<f4').reshape(-1,156,7)[i-1,0,4:]
            x,y=float(xyz[0]),float(xyz[1])
        o.location=(x-.017,y-1/.18,.825);o.rotation_euler=(math.pi/2,0,0)
        s.render.filepath=str(target);bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True,scene=s.name)
        print('FINISHED',target.name,flush=True)
def main():
    run('edit','master',[(None,1,1)])
    for role in ['master','game']:
        for name in ['source','split']:
            run(name,role,[('seat',2180,64),('seat',2223,107),('seat',2233,117),('both',1578,78)])
if __name__=='__main__':main()
