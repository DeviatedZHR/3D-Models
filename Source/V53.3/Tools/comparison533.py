"""Rebuild the six inspection scenes in a fresh Blender session from the bundled glTF files."""
from pathlib import Path
import bpy,math
from mathutils import Quaternion
root=Path(__file__).resolve().parents[1]/'Blender'
def populate():
    scenes=[
     ('垂臂 · 左 S0 右 S1','F171-MCP',2,1),
     ('肩臂灰模 · 左 S0 右 S1','Body-MCP',2,1),
     ('举臂与交臂 · S0 S1','F037-F130-MCP',4,1),
     ('外套动态 · 左 S0 右 S1','Garment-F001-170',2,37),
     ('肩部动态 · 左 S0 右 S1','Shoulder-F001-170',2,130),
     ('腰裙 · 白裙与外衣 S0 S1','Layers-MCP',4,1)]
    ctx=bpy.context
    for label,stem,count,t in scenes:
        name='V53.3 · '+label
        if name in bpy.data.scenes: continue
        s=bpy.data.scenes.new(name);ctx.window.scene=s;s.render.fps=24
        bpy.ops.import_scene.gltf(filepath=str(root/('V53.3-'+stem+'.glb')))
        assert len(s.objects)==count
        if t>1:
            s.frame_start=1;s.frame_end=170
            for f,k in [(1,'垂臂'),(13,'平举'),(37,'过顶'),(85,'招手'),(120,'屈肘'),(130,'交臂'),(140,'迈步'),(150,'屈膝'),(160,'坐姿')]:s.timeline_markers.new(k,frame=f)
        for o in s.objects:
            o.select_set(False)
            if t>1:
                assert len(o.data.shape_keys.key_blocks)==170
                for p in o.data.polygons:p.use_smooth=True
        s.frame_set(t)
    ctx.window.scene=bpy.data.scenes['V53.3 · 肩臂灰模 · 左 S0 右 S1']
    for a in ctx.screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.overlay.show_overlays=False
            if not bpy.app.background:v.shading.type='MATERIAL'
            r=v.region_3d;r.view_perspective='ORTHO';r.view_rotation=Quaternion((1,0,0),math.pi*.5)
            r.view_location=(0.,0.,1.21);r.view_distance=1.99*v.lens/72;a.tag_redraw()
    print('V53.3 preview OK',[(s.name,len(s.objects),s.frame_current) for s in bpy.data.scenes if s.name.startswith('V53.3')],flush=True)
if bpy.app.background:populate()
else:bpy.app.timers.register(populate,first_interval=.4)
