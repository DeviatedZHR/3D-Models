"""Clear the crossing of the two free edges along the front collar.

Evaluate both edge axes in garment space before 0943 samples its anchors.
The facing edge is 0943[50,51] = 0937[212],0940[408]. The panel edge
is 0940[230,234]. Only a closing signed gap generates a normal response.
"""
def install_edgeguard(s):
 import bpy
 def ob(k):return next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') and not o.hide_render)
 panel,collar=ob('0940'),ob('0937')
 title='S1 · 前襟交叉边净空'
 assert not panel.modifiers.get(title)
 g=bpy.data.node_groups.new(title,'GeometryNodeTree');rows={}
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,i,lab):
  n=g.nodes.new(t);k=rows.get(i,0);rows[i]=k+1;n.location=(212*i,542-320*k);n.width=176;n.label=lab;return n
 def link(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def op(t,x,y,i,lab,vec=True):
  n=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',i,lab);n.operation=t
  link(n,0,x)
  if y is not None:link(n,'Scale' if t=='SCALE' else 1,y)
  return n.outputs['Value' if t=='DOT_PRODUCT' else 0]
 inp=node('NodeGroupInput',0,'外衣原位').outputs[0]
 p=node('GeometryNodeInputPosition',0,'变形后位置').outputs[0]
 src=node('GeometryNodeObjectInfo',0,'翻领');src.transform_space='RELATIVE';link(src,'Object',collar)
 def get(k,geo=inp):
  n=node('GeometryNodeSampleIndex',1,'边端 '+str(k));n.domain='POINT';n.data_type='FLOAT_VECTOR'
  link(n,'Geometry',geo);link(n,'Index',k);link(n,'Value',p);return n.outputs[0]
 a,b,c,d=get(230),get(234),get(212,src.outputs['Geometry']),get(408)
 u=op('SUBTRACT',a,b,2,'前襟边')
 v=op('SUBTRACT',c,d,2,'缝边')
 axis=op('NORMALIZE',op('CROSS_PRODUCT',u,v,3,'共同法向'),None,4,'归一化')
 gap=op('DOT_PRODUCT',op('SUBTRACT',b,d,2,'边端差'),axis,5,'有向挤入量')
 # Preserve separated poses exactly. A small submicrometre reserve covers
 # position quantization. Limit displacement even for a folded-back collar.
 push=op('ADD',gap,0.00000018,6,'浮点余量',False)
 push=op('MAXIMUM',push,0.,7,'受压才移动',False)
 push=op('MINIMUM',push,0.000160,8,'局部限幅',False)
 off=op('SCALE',axis,op('MULTIPLY',push,-1.32,9,'补偿边端杠杆',False),10,'脱离方向')
 idx=node('GeometryNodeInputIndex',8,'顶点编号').outputs[0]
 sel=node('ShaderNodeMath',9,'共享端点');sel.operation='COMPARE'
 link(sel,0,idx);link(sel,1,234.);link(sel,2,.1)
 move=node('GeometryNodeSetPosition',11,'保持 0943 联动')
 link(move,'Geometry',inp);link(move,'Selection',sel.outputs[0]);link(move,'Offset',off)
 link(node('NodeGroupOutput',12,'同步面片'),0,move.outputs[0])
 panel.modifiers.new(title,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=title,panel=[230,234],seam=[50,51],max_mm=.2112,buffer_mm=.00018)
