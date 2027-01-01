import bpy,sys,math,os,json,numpy as np
from pathlib import Path
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent
B=bpy.data
def scene_open(path,e2=False):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
 sc.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 if e2:
  sc['V512_Model']=3;sc.update_tag();sc.frame_set(1)
 bpy.context.view_layer.update()
 return sc
def gpu(sc):
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for d in pref.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU' if any(d.use for d in pref.devices) else 'CPU'
def studio(sc,lanes=1):
 sc.render.engine='CYCLES'
 sc.render.use_persistent_data=True;sc.cycles.samples=7;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1;sc.cycles.transparent_max_bounces=5
 sc.render.resolution_percentage=100;sc.render.use_compositing=False;sc.render.use_sequencer=False
 sc.render.film_transparent=True
 sc.render.image_settings.file_format='WEBP';sc.render.image_settings.quality=96;sc.render.image_settings.color_mode='RGBA'
 sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.view_settings.exposure=0;sc.view_settings.gamma=1
 sc.render.pixel_aspect_x=sc.render.pixel_aspect_y=1
 for o in sc.objects:
  if o.type=='MESH'and not o.name.startswith(('Game_','V52.','Ref.')):o.hide_render=True
 if not sc.camera or sc.camera.name!='V52 / Camera':
  cam=B.cameras.new('V52 / 视图');c=B.objects.new('V52 / Camera',cam);sc.collection.objects.link(c);sc.camera=c
 sc.camera.data.type='ORTHO';sc.camera.data.clip_end=100.
 sc.render.filepath='//../Review/look.png'
 camera(sc,0,lanes)
def camera(sc,a,n=1,zoom=False):
 cam=sc.camera;t=math.radians(a)
 sc.render.resolution_x=(960 if zoom else 816)*n;sc.render.resolution_y=1116 if not zoom else 1120
 cam.data.ortho_scale=max(sc.render.resolution_x,sc.render.resolution_y)/(1250. if zoom else 600.)
 cam.location=(8*math.sin(t),-8*math.cos(t),1.062 if zoom else .876)
 cam.rotation_euler=(math.pi/2,0,t)
def shot(sc,name,trial=False):
 if trial:sc.render.image_settings.file_format='PNG'
 sc.render.filepath=str((D/'Temp' if trial else D/'Review')/(name+('.png' if trial else '.webp')))
 bpy.context.window.scene=sc;bpy.context.view_layer.update()
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=sc.name)
 print('Done',name,flush=True)
def light(sc,axis,power,color):
 li=B.lights.new('Daylight','SUN');li.energy=power;li.angle=.37;li.color=color
 o=B.objects.new('Softbox',li);sc.collection.objects.link(o);o.rotation_euler=Vector(axis).to_track_quat('-Z','Y').to_euler()
def claylight(sc):
 sc.world=B.worlds.new('Day');sc.world.use_nodes=True
 n=sc.world.node_tree.nodes['Background'];n.inputs[0].default_value=(.67,.75,.88,1);n.inputs[1].default_value=.53
 for v,p,c in [((-.77,.91,-1.16),2.72,(1,.944,.874)),((.82,-.72,-.65),2.6,(.74,.88,1.)),((.71,.68,.19),.64,(.76,.85,1.))]:light(sc,v,p,c)
if __name__=='__main__':
 opts=sys.argv[sys.argv.index('--')+1:]
 name=opts[0];old=name=='E2'
 sc=scene_open(R/'V51.2/Editable/game.blend' if old else D/'Blender/V52-基石少女.blend',old)
 print(sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,[(ob.name,ob.data.energy) for ob in sc.objects if ob.type=='LIGHT'])
 studio(sc);gpu(sc)
 for ang in opts[1:]:
  if ang=='trial':continue
  zoom=ang.startswith('z');a=int(ang.lstrip('z'));camera(sc,a,1,zoom)
  shot(sc,name+'-'+ang,'trial' in opts)

