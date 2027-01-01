from pathlib import Path
import bpy,sys,numpy as np,time,math
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53.14/Tools')]
from b14 import *
from studio535 import shot,engine
from inner15 import apply
root=Path(__file__).resolve().parents[1]
from mathutils import Vector
def lightmat(name,base,wire=False):
 m=mat(name,base);nt=m.node_tree
 bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.47
 if wire:
  n=nt.nodes.new('ShaderNodeWireframe');n.use_pixel_size=True;n.inputs[0].default_value=1.2
  mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(*base,1);mix.inputs[2].default_value=(.015,.085,.16,1)
  nt.links.new(n.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
 return m
def shoot(tag):
 if 'disk' in sys.argv:
  bpy.ops.wm.open_mainfile(filepath=str(next((root/'Blender').glob('*.blend'))),load_ui=False)
  sc=next(sc for sc in B.scenes if sc.get('trial')==tag);activate(sc,171)
  oo=ids(sc)
 else:
  sc,oo,_=get14('B1');activate(sc,171)
  if tag=='C1':apply(sc,oo)
 engine();sc.render.image_settings.file_format='WEBP';sc.render.image_settings.color_mode='RGBA'
 dr=oo['Dress'];skin=oo['0972'];dr['inspect']='solo'
 for ob in sc.objects:
  if ob.type=='MESH' and ob not in [dr,skin]:ob.hide_render=True
 for f,a,ctr,width,pitch,name in [
  (171,176,(0,10,1337),393,1,'back'),
  (171,153,(80,31,1278),117,0,'arm'),
  (37,151,(70,35,1281),159,0,'raise')]:
  shot(sc,root/'Review'/f'inner{tag}-{name}.webp',f,a,ctr,width,(840,478),10,pitch)
 # Neutral lighting in a disposable scene.
 for ob in sc.objects:
  if ob.type=='LIGHT':ob.hide_render=True
 w=sc.world=bpy.data.worlds.new('V53.15 inspection')
 w.use_nodes=True;bg=w.node_tree.nodes.get('Background')
 bg.inputs[0].default_value=(.84,.89,.95,1);bg.inputs[1].default_value=.32
 sun=bpy.data.lights.new('rotating light','SUN');sun.energy=2.9;sun.angle=.8
 axis=bpy.data.objects.new('moving sun',sun);sc.collection.objects.link(axis)
 wire=lightmat('wire',(.76,.84,.93),True)
 clay=lightmat('clay',(.58,.66,.76))
 claybody=lightmat('skin',(.32,.36,.42))
 for slot in skin.material_slots:slot.link='OBJECT';slot.material=claybody
 def setdress(m):
  for slot in dr.material_slots:slot.link='OBJECT';slot.material=m
 def lights(az):
  a=math.radians(az)
  v=Vector((math.sin(a),math.cos(a),.38))
  axis.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 lights(20);setdress(wire)
 for name,a,ctr,width in [('wire',153,(80,31,1278),117),('center',176,(0,41,1360),176),('waist',171,(0,20,1151),185)]:
  shot(sc,root/'Review'/f'inner{tag}-{name}.webp',171,a,ctr,width,(840,478),8,0)
 setdress(clay)
 for idx,ang in enumerate([-65,-32,0,32,65]):
  lights(ang)
  shot(sc,root/'Review'/f'inner{tag}-lit{idx}.webp',171,176,(0,10,1337),393,(840,478),9,1)
 sc.render.use_persistent_data=False
if __name__=='__main__':
 for tag in ['B1','C1']:shoot(tag)

