from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from mathutils import Vector
import wireFinish
T=ROOT541/'Temp'
def draw(s,name,angle,elev,center,width,dim=(960,636),mat=True):
 s.render.engine='BLENDER_WORKBENCH'
 s.render.image_settings.file_format='PNG';s.render.film_transparent=False
 d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL'if mat else 'SINGLE';d.single_color=(.55,.58,.62)
 d.studio_light='paint.sl';d.show_specular_highlight=True;d.show_cavity=False;d.show_object_outline=False;d.show_shadows=False
 d.background_type='WORLD'
 s.camera.data.type='ORTHO';s.camera.data.ortho_scale=width*.001
 s.camera.data.shift_x=s.camera.data.shift_y=0
 a,e=np.deg2rad([angle,elev]);n=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
 s.camera.location=Vector(center)*.001+n*2.25;s.camera.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
 s.render.resolution_x=dim[0];s.render.resolution_y=dim[1];s.render.resolution_percentage=100
 s.render.use_compositing=False;s.render.use_border=False;s.render.filepath=str(T/(name+'.png'))
 C.view_layer.update();bpy.ops.render.render(write_still=True,scene=s.name)
if __name__=='__main__':
 s,o=load541('B1',out);b16.activate(s,171);now='final' in sys.argv
 print('base color',[(k,o[k].data.materials[0].diffuse_color[:])for k in ['0942','0956','0939','0972']])
 for it in [0,1]:
  if now and it==0:continue
  if it==1 and not now:wireFinish.apply(s,o)
  tag='wireFinal' if now else ('wireTest' if it==1 else 'wireOrig')
  draw(s,tag+'Ref',-148.73,34.86,(-319.28,.07,997.05),283.66)
  draw(s,tag+'Front',-36,20,(-282,-45,1027),262)
  draw(s,tag+'Full',-90,8,(-302,-26,1018),256)

