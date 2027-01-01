"""Wearable detail. Rest-space attributes are shaded on the evaluated geometry."""
def install_silk61():
 def label(g,l):return next(n for n in g.nodes if n.label==l)
 def edit(objname):
  nonlocal g,child,x
  g=get(objname).data.materials[0].node_tree
  child=next(n for n in g.nodes if n.type=='EMISSION').inputs['Color']
  x=-2100
  return child.links[0].from_socket
 g=child=None;x=0
 def node(typ,l,row=0):
  nonlocal x
  z=g.nodes.new('ShaderNode'+typ);z.label='61 · '+l
  z.location=(x,-2550-430*row);x+=185
  return z
 def con(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def attr(name):
  z=node('Attribute',name,1);z.attribute_name=name
  v=node('SeparateXYZ','局部裁片坐标',1);con(v,0,z.outputs['Vector']);return v.outputs
 def mat(op,a,b,l):
  z=node('Math',l,1);z.operation=op;con(z,0,a)
  if b is not None:con(z,1,b)
  return z.outputs[0]
 def fade(u,a,b,l):
  z=node('MapRange',l,1);z.interpolation_type='SMOOTHERSTEP'
  for i,v in enumerate((u,a,b,0.,1.)):con(z,i,v)
  return z.outputs[0]
 def color(base,target,t,l,mode='MULTIPLY'):
  z=node('MixRGB',l);z.blend_type=mode
  for i,v in enumerate((t,base,target)):con(z,i,v)
  return z.outputs[0]
 def mul(a,b):return mat('MULTIPLY',a,b,'区间')
 def add(a,b):return mat('ADD',a,b,'平移')
 def absolute(a):return mat('ABSOLUTE',a,None,'离缝距离')
 def setv(ob,k,v):
  m=ob.data;assert k not in m.attributes
  aa=m.attributes.new(k,'FLOAT_VECTOR','POINT');aa.data.foreach_set('vector',np.array(v,'f').ravel());m.update()
 # Use the existing binding strip as a thin piping rather than a uniformly bright strip.
 tri=get('Trim');assert len(tri.data.vertices)==1455
 p=np.zeros((1455,3))
 p[:423,0]=np.tile([0.,.23,.83,1.74,2.73,3.7,4.86,7.,9.4],47)
 p[:423,1]=1.
 for k in range(6):
  idx=slice(423+k*96,519+k*96)
  p[idx,0]=np.tile(np.arange(6)/5.,16)
  p[idx,1]=2.
  p[idx,2]=np.repeat(np.linspace(0,1,16),6)
 p[999:,0]=np.tile(np.arange(6)/5.,76);p[999:,1]=3.
 setv(tri,'KS61_Piping',p)
 col=edit('Trim')
 v,area,end=attr('KS61_Piping')
 collar=fade(area,1.8,1.1,'领缘')
 loose=fade(area,2.15,2.87,'下摆')
 folds=mul(fade(area,1.1,1.9,'褶条'),fade(area,2.85,2.1,'纵褶'))
 edge=mul(collar,fade(v,1.10,.28,'银灰线'))
 hairline=mul(loose,fade(v,.55,.07,'缎边'))
 ro=mul(folds,fade(end,.49,1.,'褶底柔化'))
 col=color(col,(.889,.849,.918,1),collar,'柔白翻折')
 col=color(col,(.91,.887,.935,1),folds,'反射衰减')
 col=color(col,(1.04,1.052,1.037,1),ro,'末端过渡')
 col=color(col,(.095,.062,.123,1),mul(.79,edge),'窄领口线')
 col=color(col,(.241,.169,.236,1),mul(.62,hairline),'浮边')
 g.links.new(col,child)
 label(g,'贴合阴影').inputs[0].default_value=.383
 label(g,'领下和层间暗部').inputs['Distance'].default_value=.028
 # Reconstruct the crease along the face of the white overfold. Use the actual cut's rest positions.
 fabric=get('Dress');q=np.array([v.co for v in fabric.data.vertices])
 setv(fabric,'KS61_Drape',q)
 col=edit('Dress')
 u,v,h=attr('KS61_Drape')
 front=fade(v,-.072,-.112,'前片')
 band=mul(front,fade(h,1.13,1.029,'腰下放量'))
 d=mat('SUBTRACT',u,add(.021,mul(add(h,-.785),.139)),'叠边投影')
 core=mul(band,fade(absolute(d),.00162,.00034,'合缝'))
 under=mul(band,mul(fade(d,-.001,.003,'背向'),fade(d,.019,.002,'边影')))
 ridge=mul(band,fade(absolute(add(d,.008)),.010,.002,'缎面弧'))
 col=color(col,(.765,.724,.818,1),under,'叠边暗面')
 col=color(col,(1.113,1.107,1.126,1),ridge,'叠边曲面')
 col=color(col,(.241,.187,.248,1),core,'裁片合缝')
 g.links.new(col,child)
 # Directional occlusion cast by the moving hem. Taper at the knee to suppress the far field.
 col=edit('0972')
 _,_,height=attr('V522_CollarGuide')
 thighs=mul(fade(height,.633,.729,'大腿'),fade(height,.976,.856,'上沿'))
 occ=node('AmbientOcclusion','下摆实物遮光',1);occ.samples=20
 con(occ,'Distance',.166);con(occ,'Normal',(.03,-.53,.847))
 shadow=mul(thighs,fade(occ.outputs['AO'],.928,.457,'下摆半影'))
 col=color(col,(.694,.457,.514,1),shadow,'衣下暖影')
 g.links.new(col,child)
 # Keep the V34 form unchanged, improve contact underneath the fringe and edge clarity.
 g=bpy.data.node_groups['55 · 面部光影']
 label(g,'眼窝与衣缘接触').inputs[2].default_value=(.953,.817,.838,1)
 label(g,'短程接触 · 米').inputs['Distance'].default_value=.0106
 label(g,'暖色细缘').inputs[2].default_value=(.593,.279,.302,1)
 label(g,'颊面 · 冷暖二分').inputs[2].default_value=(1.009,.969,.938,1)
 label(g,'合眼浅暖反射').inputs[1].default_value=(.993,.953,.975,1)
 g=obj('0010').data.materials[6].node_tree
 label(g,'29 · 眼白漫反射').inputs[0].default_value=.346
 label(g,'睑下阴影').inputs[2].default_value=(.461,.419,.613,1)
 label(g,'29 · 内眦肤色过渡').inputs[2].default_value=(.896,.663,.64,1)
 g=obj('0010').data.materials[1].node_tree
 label(g,'横向反射').inputs[0].links[0].from_node.inputs[1].default_value=.482
 label(g,'琥珀外晕').inputs[2].default_value=(1.08,.769,.581,1.)
 label(g,'冰蓝反光').inputs[2].default_value=(.44,.728,1.187,1.)
 g=bpy.data.node_groups['55 · 银白发束 · 双层丝光']
 label(g,'丝光错位').inputs[1].default_value=-.208
 label(g,'窄光权重').inputs[1].default_value=.749
 label(g,'银丝窄瓣').inputs[1].default_value=302.
 label(g,'逆光 · 发束淡玫瑰').inputs[2].default_value=(1.221,1.017,1.185,1)
 label(g,'分缝衰减').inputs[1].default_value=.401
 update()
 return dict(piping=len(p),fabric=len(q),contact='geometry AO / .166 m',eyes='unchanged shape data')
