"""Local shading for the U1 lighting rig. No screen masks or time inputs."""
def install_materials60():
 changed=[]
 def group(name):return bpy.data.node_groups[name]
 def label(g,l):return next(n for n in g.nodes if n.label==l)
 def put(g,l,i,v):
  n=label(g,l);p=n.inputs[i]
  assert not p.is_linked,(l,p.name)
  if type(v)==tuple:v=v+(1.,)
  p.default_value=v;changed.append([g.name,l,i,v])
 def tint(g,l,v):put(g,l,2,v)
 def both(g,l,a,b):put(g,l,1,a);put(g,l,2,b)
 # Diffuse terminator / eye socket designed as separate areas, in head space.
 g=group('55 · 面部光影')
 both(g,'颊面 · 冷暖二分',(.851,.7,.72),(1.001,.969,.951))
 both(g,'脸侧半影宽度',-.014,.014)
 tint(g,'眼窝与衣缘接触',(.981,.918,.927))
 tint(g,'暖色细缘',(.64,.359,.35))
 both(g,'合眼浅暖反射',(.984,.957,.994),(1.068,1.092,1.071))
 g=obj('0010').data.materials[0].node_tree
 tint(g,'15 · 双颊暖反射',(1.006,.998,.995))
 tint(g,'24 · 颊面冷反射',(.024,.028,.041))
 tint(g,'下睑血色',(1.003,.975,.974))
 g=group('55 · 肩颈 · 接触与天光')
 both(g,'关节冷暖过渡',(.948,.772,.808),(1.126,1.084,1.062))
 tint(g,'布面接触',(.828,.707,.759))
 tint(g,'反射亮部',(1.044,1.059,1.083))
 g=obj('0010').data.materials[1].node_tree
 ramp=label(g,'24 · 靛蓝至月白').color_ramp
 for a,rgb in zip(ramp.elements,[(.29,.233,.59),(.69,.635,.891),(.868,.809,.951),(.765,.769,.985),(.518,.598,.946),(.279,.346,.735),(.133,.167,.457),(.10,.106,.354),(.049,.039,.183),(.026,.025,.081)]):
  a.color=(*rgb,1)
 tint(g,'24 · 琥珀透光',(1.087,.702,.118))
 both(g,'24 · 金色透光',(1.137,.858,.14),(1.08,.875,.218))
 tint(g,'琥珀外晕',(1.042,.726,.477))
 tint(g,'下方弧光',(1.025,.917,.809))
 tint(g,'冰蓝反光',(.459,.783,1.124))
 tint(g,'横向反射',(1.14,1.083,1.09))
 label(g,'横向反射').inputs[0].links[0].from_node.inputs[1].default_value=.377
 label(g,'冰蓝反光').inputs[0].links[0].from_node.inputs[1].default_value=.727
 g=group('55 · 虹膜 · 视线与睑影')
 both(g,'上睑透射带',.525,.829)
 tint(g,'瞳面折光',(.494,.481,.772))
 put(g,'月白下缘','To Max',.194)
 tint(g,'下缘亮部',(1.104,1.039,1.203))
 tint(g,'主镜点',(1.39,1.37,1.47))
 # U1 still reads the old pre-skin collar guide but the new torso no longer carries it.
 # Supply only reference coordinates. Rest vertex positions, weights and UVs stay untouched.
 body=obj('0972').data
 skin=obj('0009').data.materials[0].node_tree
 guide=label(skin,'按 E2 蒙皮前坐标定位').node_tree
 key=label(guide,'蒙皮前的肩颈坐标').attribute_name
 assert body.attributes.get(key) is None and key=='V522_CollarGuide'
 ref=body.attributes.new(key,'FLOAT_VECTOR','POINT')
 points=np.empty(len(body.vertices)*3,dtype='f')
 body.vertices.foreach_get('co',points);ref.data.foreach_set('vector',points);body.update()
 # Match the coordinate at the seam with the neck's separate 220-point mesh.
 neck=obj('0009').data
 assert not neck.attributes.get(key)
 refneck=neck.attributes.new(key,'FLOAT_VECTOR','POINT')
 neckpts=np.empty(len(neck.vertices)*3,dtype='f')
 neck.vertices.foreach_get('co',neckpts);refneck.data.foreach_set('vector',neckpts);neck.update()
 put(skin,'按 E2 蒙皮前坐标定位','肩光增益',.078)
 put(skin,'按 E2 蒙皮前坐标定位','下沿深度',.159)
 put(skin,'按 E2 蒙皮前坐标定位','肩光宽度',.0043)
 put(skin,'按 E2 蒙皮前坐标定位','下沿宽度',.00385)
 put(guide,'弧形中线',1,1.363)
 slope=next(o for o in guide.nodes if o.type=='MATH' and o.operation=='MULTIPLY' and not o.inputs[1].is_linked and abs(o.inputs[1].default_value+.0032)<1.e-5)
 slope.inputs[1].default_value=.015
 put(guide,'内外起止 · 44–108 mm',1,.075)
 tint(skin,'锁骨下沿 · 暖色渐变',(1.,.544,.429))
 tint(skin,'554 · 肩颈与四肢暖色补光',(1.327,1.319,1.146))
 geo=skin.nodes.new('ShaderNodeAttribute');geo.attribute_name=key
 geo.location=(-860,-1530);geo.label='60 · 颌下暖反射 / 绑定坐标'
 sep=skin.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-602,-1490);skin.links.new(geo.outputs['Vector'],sep.inputs[0])
 tr=skin.nodes.new('ShaderNodeMapRange');tr.location=(-359,-1490);tr.interpolation_type='SMOOTHERSTEP'
 skin.links.new(sep.outputs['Z'],tr.inputs[0]);tr.inputs[1].default_value=1.38;tr.inputs[2].default_value=1.412
 mix=skin.nodes.new('ShaderNodeMixRGB');mix.location=(-140,-1480);mix.blend_type='MULTIPLY';mix.label='60 · 下颌漫反射'
 old=next(k for k in skin.nodes if k.type=='EMISSION').inputs[0]
 skin.links.new(old.links[0].from_socket,mix.inputs[1]);skin.links.new(tr.outputs[0],mix.inputs[0])
 mix.inputs[2].default_value=(.939,.765,.784,1);skin.links.new(mix.outputs[0],old)
 # Lobe width varies along the local tangent. Preserve the original reverse key.
 g=group('55 · 银白发束 · 双层丝光')
 both(g,'深银至银灰',(.228,.206,.239),(.609,.553,.58))
 tint(g,'柔白亮面',(.777,.721,.756))
 both(g,'沿发流分束',(.724,.735,.79),(1.096,1.073,1.069))
 put(g,'柔丝宽瓣',1,23.)
 put(g,'柔光权重',1,.257)
 put(g,'分缝衰减',1,.373)
 put(g,'窄光权重',1,.67)
 put(g,'银丝窄瓣',1,283.)
 put(g,'散射 · 宽','To Min',.247)
 put(g,'银光 · 细','To Min',.342)
 tint(g,'珠光反射',(1.119,1.061,1.082))
 tint(g,'逆光 · 发束淡玫瑰',(1.248,1.022,1.2))
 tint(g,'银蓝轮廓',(1.086,1.044,1.181))
 tint(g,'耳后内衬',(.364,.319,.394))
 put(g,'主边缘光比','To Max',1.075)
 for m in obj('0538').data.materials:
  for i,val in enumerate((.757,.546,.696,.73)):
   put(m.node_tree,'银发 · 切向光与层间遮蔽',i,val)
 # A shared shader group. Broad satin lobe follows normals across pleats.
 # A separate grazing term is cut by light elevation to keep the underside dark.
 h=bpy.data.node_groups.new('60 · 织物 / 斜向缎光','ShaderNodeTree')
 for q,tt,io in [('织物','Color','INPUT'),('冷边','Color','INPUT'),('柔光','Color','INPUT'),('光泽','Color','OUTPUT')]:h.interface.new_socket(name=q,in_out=io,socket_type='NodeSocket'+tt)
 def node(typ,l,x,y):
  a=h.nodes.new(typ);a.location=(x,y);a.label=l;return a
 def link(a,b):
  if isinstance(a,bpy.types.NodeSocket):h.links.new(a,b)
  else:b.default_value=a
 def mathop(op,l,m,n,x,y,vec=False):
  a=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',l,x,y);a.operation=op
  link(m,a.inputs[0]);link(n,a.inputs[1])
  return a.outputs['Value'] if op=='DOT_PRODUCT' else a.outputs[0]
 def mix(a,b,t,l,x,y):
  z=node('ShaderNodeMixRGB',l,x,y);z.blend_type='ADD'
  for v,p in zip((t,a,b),z.inputs):link(v,p)
  return z.outputs[0]
 def fade(v,l,lo,hi,x,y):
  a=node('ShaderNodeMapRange',l,x,y);a.interpolation_type='SMOOTHERSTEP'
  for m,p in zip((v,lo,hi,0.,1.),a.inputs):link(m,p)
  return a.outputs[0]
 geo=node('ShaderNodeNewGeometry','织物表面',-1230,180)
 N=geo.outputs['Normal'];V=geo.outputs['Incoming']
 nv=mathop('DOT_PRODUCT','视线夹角',N,V,-970,430,True)
 rim=mathop('POWER','纤维边缘',fade(nv,'掠射范围',.52,.0,-740,480),1.67,-520,490)
 key=mathop('DOT_PRODUCT','左上柔光',N,(-.559,-.322,.763),-970,130,True)
 cut=fade(key,'背光侧透亮',-.47,.89,-727,126)
 rim=mathop('MULTIPLY','细边受光',rim,cut,-269,430)
 axis=mathop('ADD','柔光半角',V,(.33,-.515,.79),-970,-170,True)
 normal=node('ShaderNodeVectorMath','半角单位向量',-760,-224);normal.operation='NORMALIZE';link(axis,normal.inputs[0])
 dot=mathop('DOT_PRODUCT','褶面转向',N,normal.outputs[0],-557,-219,True)
 satin=fade(dot,'柔缎高光',.793,1.,-308,-143)
 inp=node('NodeGroupInput','面料响应',-30,16)
 co=mix(inp.outputs[0],inp.outputs[1],rim,'薄边冷光',197,352)
 co=mix(co,inp.outputs[2],satin,'经纬反光',406,213)
 link(co,node('NodeGroupOutput','缎面',650,222).inputs[0])
 fabrics=[]
 for m in bpy.data.materials:
  if not m.node_tree or not m.name.startswith('V54.1 · '):continue
  navy=any(x in m.name for x in ('深蓝人字纹','藏蓝丝缎折边','帽根原色延续'))
  moon='月白细缎' in m.name;layer='叠裙 /' in m.name
  if not (navy or moon or layer):continue
  g=m.node_tree
  em=next((u for u in g.nodes if u.type=='EMISSION' and u.inputs[0].is_linked),None)
  if not em:continue
  dress='Dress' in m.name
  if navy:
   if any(u.label=='冷暗暖明' for u in g.nodes):
    both(g,'冷暗暖明',(.246,.232,.382),(.522,.504,.637))
   edge=(.139,.15,.23);spec=(.016,.024,.057)
  elif dress:
   both(g,'受光与背光',(.245,.216,.285),(.911,.872,.88))
   both(g,'554 · 柔缎 · 映色',(.795,.739,.742),(.591,.532,.623))
   put(g,'贴合阴影',0,.44)
   v=label(g,'受光与背光').inputs[0].links[0].from_node
   if v.type=='MAP_RANGE':
    v.inputs[1].default_value=-.335;v.inputs[2].default_value=.877;v.interpolation_type='SMOOTHERSTEP'
   edge=(.195,.21,.253);spec=(.133,.119,.119)
  elif moon:
   if any(u.label=='冷暗暖明' for u in g.nodes):
    both(g,'冷暗暖明',(.453,.421,.598),(1.041,.966,.969))
   edge=(.113,.124,.152);spec=(.058,.045,.058)
  else:edge=(.041,.046,.061);spec=(.013,.012,.02)
  old=em.inputs[0].links[0].from_socket
  n=g.nodes.new('ShaderNodeGroup');n.node_tree=h;n.label='60 · 依照裁片朝向映光'
  n.location=(em.location.x-230,em.location.y+330)
  g.links.new(old,n.inputs[0]);n.inputs[1].default_value=(*edge,1);n.inputs[2].default_value=(*spec,1)
  g.links.new(n.outputs[0],em.inputs[0]);fabrics.append(m.name)
 g=group('554 · 光羽偏光')
 both(g,'554 · 偏光渐层',(1.126,.732,1.059),(.898,1.117,1.109))
 tint(g,'554 · 青蓝过渡',(.831,1.082,1.214))
 update()
 return dict(inputs=changed,fabrics=fabrics,group=h.name)
