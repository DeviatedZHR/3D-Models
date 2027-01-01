"""Render physical previews from the reopened native projects. Preserve their authored lighting."""
from pathlib import Path
import bpy,sys,numpy as np,math
from mathutils import Vector
P=Path(__file__).resolve().parents[1]
dest=P/'Validation/V50'
for role in ('game','master'):
 f=P/'Temp/Blender'/(role+'-finished.blend')
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(t for t in bpy.data.scenes if t.name.startswith(('01','40')))
 s.render.engine='CYCLES'
 s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=10
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
 s.render.film_transparent=True;s.render.resolution_x=600;s.render.resolution_y=700;s.render.resolution_percentage=100
 s.render.use_border=False;s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
 s.render.threads_mode='FIXED';s.render.threads=4
 s.render.use_persistent_data=True
 cam=bpy.data.cameras.new('50 · 交付复核');o=bpy.data.objects.new(cam.name,cam);s.collection.objects.link(o)
 cam.type='ORTHO';cam.clip_end=50
 for frame,yaw in [(749,83),(719,0)]:
  s.frame_set(frame);s.camera=o
  focus=Vector((0.,0.,1.26 if frame==749 else .835))
  cam.ortho_scale=.58 if frame==749 else 1.91
  a=math.radians(yaw);o.location=focus+Vector((math.sin(a)*5,-math.cos(a)*5,0))
  o.rotation_euler=(focus-o.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(dest/(role+'-F%d.png'%frame))
  bpy.context.view_layer.update()
  bpy.ops.render.render(write_still=True,scene=s.name)

