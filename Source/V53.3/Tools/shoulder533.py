"""S1: taper lateral deltoid and tailor the rolled rim with a rotation-driven allowance."""
import numpy as np
from sleeve12 import frame,mesh,points
def sm(u):
 t=np.clip(u,0.,1.);return t*t*(3.-2.*t)
def bell(t):return np.exp(-t*t)
def move(o,arm,vec,keyname,drv=''):
 if np.max(abs(vec))<.001:return
 sk=o.data.shape_keys
 if not sk:o.shape_key_add(name='Basis',from_mix=False)
 key=o.shape_key_add(name=keyname,from_mix=False)
 q=np.empty(vec.shape,'f');o.data.shape_keys.key_blocks[0].data.foreach_get('co',q.ravel())
 q+=vec*.001
 key.data.foreach_set('co',q.ravel())
 key.value=1.
 if drv:
  dr=key.driver_add('value').driver;dr.type='SCRIPTED'
  for nm,bone in [('s','UpperArm_1'),('e','Forearm_1'),('a','UpperArm_1'),('b','Forearm_1')]:
   v=dr.variables.new();v.name=nm;v.type='TRANSFORMS';t=v.targets[0];t.id=arm
   t.bone_target='DEF-'+bone+'.'+drv;t.transform_type='LOC_Z' if nm in 'se' else 'LOC_Y';t.transform_space='WORLD_SPACE'
  dr.expression='smoothstep(0.097,0.148,s-e-abs(a-b)*0.68)'
 o.data.shape_keys.update_tag();o.data.update();o.update_tag()
def sculpt(p):
 x,y,z=p.T;u=np.abs(x);sg=np.sign(x)
 # Collarbone arcs and the supraclavicular hollow stay subtle under the high neck.
 win=sm((u-18)/23)*sm((123-u)/29)*sm((-y-8)/18)
 arch=1360.0+.30*(u-39)+2.3*np.sin((u-25)*.046)
 crest=1.48*bell((z-arch)/7.7)-.89*bell((z-arch-10.1)/8.8)-.28*bell((z-arch+13)/8.5)
 tendon=bell((u-31+.21*(z-1380))/5.8)*bell((z-1392)/27)*sm((-y-9)/23)
 v=-win*crest-.49*tendon
 # Posterior plane and a soft junction with the trapezius.
 v+=sm((y-19)/25)*(1.18*bell((u-73)/26)*bell((z-1350+.13*(u-58))/18)-.66*bell((u-96)/17)*bell((z-1341)/29))
 rise=-1.23*bell((u-69)/20)*sm((z-1368)/28)*sm((1420-z)/18)*bell((y+5)/38)
 rise+=.52*bell((u-94)/18)*bell((z-1394)/14)*bell((y+7)/37)
 # Blend the ridge through the acromion. Keep the clavicle root and the armhole intact.
 rise-=4.15*bell((u-113.6)/15.4)*bell((z-1388.7)/21)*bell((y+9)/34)
 rise-=.84*bell((u-103.8)/19.1)*bell((z-1388.)/18)*bell((y-17.)/16)
 side=bell((u-131)/19)*bell((z-1343)/31)*bell((y+6)/32)
 return np.c_[sg*.38*side,v,rise]*sm((z-1311)/16)[:,None]
import bpy
attribute='ks533_prefit'
def refit(o,arm):
 g=bpy.data.node_groups.new('V533 · 肩袖共同收弧 / '+o.name,'GeometryNodeTree')
 for i in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=i,socket_type='NodeSocketGeometry')
 def node(t,x,z):
  n=g.nodes.new(t);n.location=(x,z);return n
 def put(a,b):
  if isinstance(a,(float,int)):b.default_value=a
  else:g.links.new(a,b)
 def op(t,a,b,x,z):
  n=node('ShaderNodeMath',x,z);n.operation=t;put(a,n.inputs[0]);put(b,n.inputs[1]);return n.outputs[0]
 def fall(a,lo,hi,x,z):
  n=node('ShaderNodeMapRange',x,z);n.interpolation_type='SMOOTHSTEP';n.clamp=True;put(a,n.inputs[0]);put(lo,n.inputs[1]);put(hi,n.inputs[2]);return n.outputs[0]
 inp=node('NodeGroupInput',-930,450);out=node('NodeGroupOutput',1480,400)
 store=node('GeometryNodeStoreNamedAttribute',-620,490);store.data_type='FLOAT_VECTOR';store.domain='POINT'
 store.inputs['Name'].default_value=attribute
 pos=node('GeometryNodeInputPosition',-1020,20).outputs[0]
 put(pos,store.inputs['Value']);put(inp.outputs[0],store.inputs[0])
 xyz=node('ShaderNodeSeparateXYZ',-810,20);put(pos,xyz.inputs[0]);x,y,z=xyz.outputs
 u=op('ABSOLUTE',x,0,-620,110);sg=op('SIGN',x,0,20,-780)
 w=fall(u,.081,.180,-420,170);low=fall(z,1.250,1.359,-420,-110);top=fall(z,1.417,1.377,-420,-420)
 # The same displacement field is sampled on both sides of each seam.
 tx=op('MULTIPLY',top,low,-190,-230);w=op('MULTIPLY',w,tx,0,20)
 f=[]
 for j,side in enumerate(('R','L')):
  n=node('ShaderNodeValue',-400,-790-j*150);n.label='落臂 '+side;val=n.outputs[0];val.default_value=1.
  dr=val.driver_add('default_value').driver;dr.type='SCRIPTED'
  for key,bone in [('s','UpperArm_1'),('e','Forearm_1'),('a','UpperArm_1'),('b','Forearm_1')]:
   v=dr.variables.new();v.name=key;v.type='TRANSFORMS';t=v.targets[0];t.id=arm
   t.bone_target='DEF-'+bone+'.'+side;t.transform_type='LOC_Z' if key in 'se' else 'LOC_Y';t.transform_space='WORLD_SPACE'
  dr.expression='smoothstep(0.097,0.148,s-e-abs(a-b)*0.68)'
  f.append(val)
 sel=node('GeometryNodeSwitch',240,-620);sel.input_type='FLOAT'
 put(op('GREATER_THAN',x,0,0,-540),sel.inputs[0]);put(f[0],sel.inputs[1]);put(f[1],sel.inputs[2])
 w=op('MULTIPLY',w,sel.outputs[0],420,0)
 dx=op('MULTIPLY',sg,op('MULTIPLY',w,-.0088,610,0),800,0);dz=op('MULTIPLY',w,0.,710,-260)
 comb=node('ShaderNodeCombineXYZ',1000,0);put(dx,comb.inputs[0]);put(dz,comb.inputs[2])
 n=node('GeometryNodeSetPosition',1230,400);put(store.outputs[0],n.inputs[0]);put(comb.outputs[0],n.inputs['Offset']);put(n.outputs[0],out.inputs[0])
 o.modifiers.new('V533 · 肩线共形','NODES').node_group=g
def apply(sc,ob):
 frame(sc,0);arm=next(o for o in sc.objects if o.type=='ARMATURE')
 parts=['0972','0937','0938','0939','0940','0943','0974','Dress','0954','0958','0000']
 restore=0
 o=ob['0972'];move(o,arm,sculpt(points(mesh(o))),'V533 · 锁骨弧与肩胛面')
 # Preserve the upstream fitting cage when GN nodes bind accessories and seams.
 for k in parts:
  o=ob[k]
  for mod in o.modifiers:
   if mod.type!='NODES':continue
   g=mod.node_group
   for nd in list(g.nodes):
    if nd.type!='OBJECT_INFO' or nd.inputs[0].default_value not in [ob[t] for t in parts]:continue
    if not nd.outputs['Geometry'].links:continue
    assert nd.transform_space=='RELATIVE' and not nd.inputs[1].default_value
    links=[l.to_socket for l in nd.outputs['Geometry'].links]
    src=g.nodes.new('GeometryNodeInputNamedAttribute');src.data_type='FLOAT_VECTOR';src.inputs['Name'].default_value=attribute
    cache=g.nodes.new('GeometryNodeSetPosition');cache.label='读取收弧前的缝合坐标'
    cache.location=nd.location+( __import__('mathutils').Vector((215,0)) );src.location=cache.location+__import__('mathutils').Vector((0,-240))
    g.links.new(nd.outputs['Geometry'],cache.inputs[0]);g.links.new(src.outputs['Attribute'],cache.inputs['Position']);g.links.new(src.outputs['Exists'],cache.inputs['Selection'])
    for pin in links:g.links.new(cache.outputs[0],pin)
    restore+=1
  refit(o,arm)
 frame(sc,0)
 return dict(parts=parts,source_links=restore)
