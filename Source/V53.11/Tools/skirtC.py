"""Joint-responsive waist support, thigh drape and rear seat contact.
Cloth coordinates use the proxy pelvis, measured in meters.
"""
import bpy
def apply(sc,oo,src):
 g=bpy.data.node_groups.new('V53.11 · 分段垂坠与坐面承托','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=g.links.new
 def node(n,x,y):
  o=g.nodes.new(n);o.location=(194*x,240*y);return o
 def bind(a,b):
  if isinstance(a,(float,int)):b.default_value=a
  else:link(a,b)
 def math(op,a,b,x,y):
  n=node('ShaderNodeMath',x,y);n.operation=op;bind(a,n.inputs[0]);bind(b,n.inputs[1]);return n.outputs[0]
 def smooth(a,l,h,x,y):
  n=node('ShaderNodeMapRange',x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  bind(a,n.inputs[0]);bind(l,n.inputs[1]);bind(h,n.inputs[2]);return n.outputs[0]
 def value(axis,x,y,label):
  n=node('ShaderNodeValue',x,y);n.label=label
  d=n.outputs[0].driver_add('default_value').driver;d.type='SCRIPTED'
  for name,side in [('l','左'),('r','右')]:
   v=d.variables.new();v.name=name
   if axis.startswith('LOC'):
    v.type='TRANSFORMS';t=v.targets[0];t.id=src;t.bone_target=side+'足D';t.transform_type=axis;t.transform_space='WORLD_SPACE'
   else:
    v.type='ROTATION_DIFF'
    for b,t in zip([side+'足D','下半身'],v.targets):t.id=src;t.bone_target=b
  d.expression='(l+r)*.5'if axis.startswith('LOC') else 'min(l,r)'
  return n.outputs[0]
 # Motion input shared across all panels and the edge ornament.
 p=node('ShaderNodeSeparateXYZ',-10,0);link(node('GeometryNodeInputPosition',-11,0).outputs[0],p.inputs[0])
 hy=value('LOC_Y',-10,-2,'髋心 Y');hz=value('LOC_Z',-10,-3,'髋心 Z');angle=value('ROT',-10,3,'双髋屈曲')
 y=math('SUBTRACT',p.outputs[1],hy,-9,-1)
 z=math('SUBTRACT',p.outputs[2],hz,-9,-2)
 x=math('ABSOLUTE',p.outputs[0],0,-9,0)
 front=smooth(angle,.25,1.375,-8,4)
 rear=smooth(angle,.52,1.364,-8,-6)
 contact=smooth(angle,.94,1.367,-8,-7)
 # Front panels follow the thigh slope then turn down near the leading edge.
 fall=math('MULTIPLY',math('ADD',y,.074,-8,2),smooth(y,-.076,-.155,-8,3),-7,2)
 fall=math('MULTIPLY',fall,.282,-6,2)
 mid=math('MULTIPLY',smooth(y,-.064,-.255,-8,1),smooth(x,.111,.040,-8,0),-7,1)
 dip=math('MULTIPLY',mid,.024,-6,1)
 curve=math('SUBTRACT',fall,dip,-5,2)
 # Width easing keeps room for folds near the centre and rolls the two sides.
 side=math('MULTIPLY',smooth(x,.15,.234,-6,0),smooth(y,-.14,-.249,-6,-1),-5,0)
 curve=math('SUBTRACT',curve,math('MULTIPLY',side,.006,-4,0),-3,2)
 # The overlapping panels have different hem lengths. Ease the free left
 # panel independently and leave the deeper underfold clearance near +X.
 support=math('MULTIPLY',smooth(angle,.80,1.36,-6,5),smooth(p.outputs[0],.123,-.025,-6,6),-5,5)
 factor=math('MULTIPLY',smooth(p.outputs[0],.055,-.065,-6,7),.062,-5,7)
 factor=math('ADD',factor,.054,-4,7)
 drop=math('MULTIPLY',factor,math('ADD',y,.014,-4,6),-3,6)
 drop=math('MULTIPLY',drop,smooth(y,-.064,-.172,-4,4),-2,6)
 curve=math('ADD',curve,math('MULTIPLY',drop,support,-1,6),0,5)
 trunk=smooth(z,.217,.146,-4,3)
 fall=math('MULTIPLY',math('MULTIPLY',curve,trunk,-2,2),front,-1,2)
 # Reduce tension at the free lateral pleat without changing the front panel.
 ease=math('MULTIPLY',smooth(p.outputs[0],-.177,-.256,-4,9),smooth(y,-.019,-.139,-4,8),-3,9)
 fall=math('MULTIPLY',fall,math('SUBTRACT',1.,math('MULTIPLY',ease,.6,-2,9),-1,9),0,8)
 # Rear is pulled toward the sacrum at upper hip and released at seat edge.
 yy=math('SUBTRACT',y,.061,-8,-2)
 yy=math('MULTIPLY',yy,smooth(y,.039,.139,-8,-3),-7,-2)
 fy=math('MULTIPLY',yy,-.380,-6,-2)
 back=math('MULTIPLY',smooth(z,-.133,.005,-8,-4),smooth(z,.205,.075,-8,-5),-7,-4)
 dy=math('MULTIPLY',math('MULTIPLY',fy,back,-5,-3),rear,-4,-3)
 # Pelvis-relative seat restraint. Smooth progressive compression leaves a finite
 # residual spacing between the two cloth faces at full contact.
 a=math('SUBTRACT',-.0995,z,-7,-7)
 a2=math('ADD',math('MULTIPLY',a,a,-6,-7),.00018,-5,-7)
 lift=math('MULTIPLY',math('ADD',a,math('SQRT',a2,0,-4,-7),-3,-7), .406,-2,-7)
 lift=math('MULTIPLY',lift,smooth(y,-.28,-.12,-4,-5),-1,-6)
 dz=math('ADD',fall,math('MULTIPLY',lift,contact,0,-5),1,0)
 off=node('ShaderNodeCombineXYZ',2,0);link(dy,off.inputs[1]);link(dz,off.inputs[2])
 gain=node('GeometryNodeInputNamedAttribute',2,-3);gain.data_type='FLOAT';gain.inputs['Name'].default_value='v5311_skirt_relief'
 dd=node('ShaderNodeVectorMath',3,0);dd.operation='SCALE';link(off.outputs[0],dd.inputs[0]);link(math('SUBTRACT',1.,gain.outputs[0],3,-2),dd.inputs[3])
 am=node('GeometryNodeInputNamedAttribute',-1,-10);am.data_type='FLOAT';am.inputs['Name'].default_value='v5311_skirt_seat'
 add=node('ShaderNodeCombineXYZ',4,-2);link(math('MULTIPLY',math('MULTIPLY',math('MULTIPLY',smooth(z,0.052,-.122,0,-8),am.outputs[0],1,-8),gain.outputs[0],2,-8),math('MULTIPLY',contact,.031,2,-9),3,-7),add.inputs[2])
 fdd=node('ShaderNodeVectorMath',5,0);fdd.operation='ADD';link(dd.outputs[0],fdd.inputs[0]);link(add.outputs[0],fdd.inputs[1])
 out=node('GeometryNodeSetPosition',6,2);link(node('NodeGroupInput',1,3).outputs[0],out.inputs[0]);link(fdd.outputs[0],out.inputs['Offset']);link(out.outputs[0],node('NodeGroupOutput',7,2).inputs[0])
 for lab in ['Dress','0940','Cascade','Middle','Turn','0952','0953']:
  o=oo[lab];m=o.modifiers.new('V53.11 · 裙片与座面','NODES');m.node_group=g;o.update_tag()
 import numpy as np
 from cloth538 import attr
 from pathlib import Path
 path=Path(__file__).resolve().parent/'skirtRelief.npy'
 attr(oo['Dress'],'v5311_skirt_relief',np.load(path))
 attr(oo['Dress'],'v5311_skirt_seat',np.load(path.parent/'skirtSeat.npy'))
 bpy.context.view_layer.update()
