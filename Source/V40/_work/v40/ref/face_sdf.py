"""Use the shared face layout in this authorized private project only.
Input axes for V39.6 in Blender: X screen right, -Y anterior, Z superior.
No per-view UV edits. Build only in an unsaved test copy.
"""
import bpy,math
def add_sdf(mat,image,mix=1.,mode="B"):
 T=mat.node_tree;K=T.nodes;L=T.links.new
 if mode=="C":
  g=next(n for n in K if n.type=='GROUP'and n.node_tree.name.startswith('37 · 颊面与眼窝'))
  g.node_tree=g.node_tree.copy()
  T=g.node_tree;K=T.nodes;L=T.links.new
 f=K.new('NodeFrame');f.name=f.label='V40 · 参考 SDF / 頭部局部光向 · A-B'
 def n(ty,label,x,y):
  k=K.new('ShaderNode'+ty);k.label=k.name='V40 / '+label;k.parent=f;k.location=(x*200,y*180);k.width=180;return k
 def val(node,i,v):
  if isinstance(v,bpy.types.NodeSocket):L(v,node.inputs[i])
  else:node.inputs[i].default_value=v
 def op(kind,a,b,label,x,y):
  m=n('Math',label,x,y);m.operation=kind;val(m,0,a)
  if b is not None:val(m,1,b)
  return m.outputs[0]
 def interp(a,b,r,label,x,y):
  k=n('MixRGB',label,x,y);val(k,0,r);val(k,1,a);val(k,2,b);return k.outputs[0]
 vec=n('Group','已绑定的头局部光向',0,1);vec.node_tree=bpy.data.node_groups['37 · 头部光向']
 sep=n('SeparateXYZ','头局部 X 与 Y',1,1);L(vec.outputs[0],sep.inputs[0]);X,Y=sep.outputs[:2]
 dx=op('ABSOLUTE',X,None,'侧向量',2,2);forward=op('MULTIPLY',Y,-1,'头部向前',2,1)
 az=op('ARCTAN2',dx,forward,'与面朝向夹角',3,2)
 theta=op('DIVIDE',az,math.pi,'归一化偏角',4,2)
 u=n('UVMap','UV0',0,-1);u.uv_map='UV0'
 s=n('SeparateXYZ','拆分 UV',1,-1);L(u.outputs[0],s.inputs[0]);inv=op('SUBTRACT',1,s.outputs[0],'镜像 U',2,-1)
 v=n('CombineXYZ','镜像 UV',3,-1);L(inv,v.inputs[0]);L(s.outputs[1],v.inputs[1])
 def q(uv,y,tag):
  tx=n('TexImage',tag,4,y);tx.image=image;tx.interpolation='Linear';L(uv,tx.inputs[0])
  sp=n('SeparateXYZ','通道 '+tag,5,y);L(tx.outputs[0],sp.inputs[0])
  return op('MULTIPLY',op('ADD',sp.outputs[0],sp.outputs[1],'R+G '+tag,6,y),.5,'红绿均值 '+tag,7,y)
 qa=q(u.outputs[0],-1,'负侧');qb=q(v.outputs[0],-3,'正侧')
 a=op('ADD',op('MULTIPLY',X,11,'正中交叉窗',4,0),.5,'方向权重',5,0);a.node.use_clamp=True
 avg=op('ADD',qa,op('MULTIPLY',op('SUBTRACT',qb,qa,'侧差',8,-1),a,'连续接缝',9,-1),'采样距离',10,0)
 delta=op('SUBTRACT',avg,theta,'相对角度',11,1)
 gain=op('MULTIPLY',delta,21,'过渡斜率',12,1)
 denom=op('ADD',op('EXPONENT',gain,None,'指数',13,1),1,'归一分母',14,1)
 shadow=op('DIVIDE',1,denom,'面颊遮蔽',15,1)
 if mode=="C":
  old=K[31].outputs[0];links=[l.to_socket for l in old.links]
  mask=op('ABSOLUTE',op('SUBTRACT',s.outputs[0],.5,'中线',7,-4),None,'距中线',8,-4)
  m=n('MapRange','鼻梁保留',9,-4);m.interpolation_type='SMOOTHSTEP'
  L(mask,m.inputs[0]);m.inputs[1].default_value=.012;m.inputs[2].default_value=.11
  gate=op('MULTIPLY',m.outputs[0],mix,'SDF 混合上界',10,-4)
  lit=op('SUBTRACT',1.,shadow,'SDF 亮区',16,1)
  resid=op('SUBTRACT',lit,old,'替换分区',17,1)
  val2=op('ADD',old,op('MULTIPLY',resid,gate,'局部混合',18,1),'单层明暗',19,1)
  for i in links:L(val2,i)
  f.location=(-2400,-6800);return val2.node
 src=next(q for q in K if q.type=='EMISSION'and q.outputs[0].is_linked)
 base=src.inputs[0].links[0].from_socket
 tone=interp((1.,1.,1.,1.),(.76,.665,.74,1),shadow,'冷暖半影',16,1)
 col=interp(base,tone,mix,'保留面部底色',17,1);col.node.blend_type='MULTIPLY';L(col,src.inputs[0])
 f.location=(src.location.x-3900,src.location.y-2800);return col.node

