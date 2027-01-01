"""L1 body studio pass. Only the B1 garment/body shader graphs, in scene-linear space."""
def apply554textile():
 assert s.get('trial')=='B1'
 frozen={m for a in bpy.data.scenes if a!=s for o in a.objects if o.type=='MESH' for m in o.data.materials}
 frozen.update(m for k in ('0010','0012','0422','0423','0538','0539') for m in obj(k).data.materials)
 edited=set()
 def graph(m):
  assert m not in frozen and m not in edited and m.node_tree
  edited.add(m);return m.node_tree
 def add(t,typ,label,x,y):
  n=t.nodes.new('ShaderNode'+typ);n.label='554 · '+label;n.location=(x,y);n.width=176;return n
 def plug(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):n.id_data.links.new(v,n.inputs[i])
  else:
   assert not n.inputs[i].is_linked
   n.inputs[i].default_value=v
 def mix(t,mode,label,fac,c1,c2,x,y):
  n=add(t,'MixRGB',label,x,y);n.blend_type=mode
  for i,v in enumerate((fac,c1,c2)):plug(n,i,v)
  return n.outputs[0]
 def ramp(t,label,v,a,b,c,d,x,y):
  n=add(t,'MapRange',label,x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for i,u in enumerate((v,a,b,c,d)):plug(n,i,u)
  return n.outputs[0]
 def start(t):
  n=next(q for q in t.nodes if q.type=='EMISSION')
  return n,n.inputs[0].links[0].from_socket,n.location.x-450,min(q.location.y for q in t.nodes)-510
 def node(t,l):return next(n for n in t.nodes if n.label==l)
 def setval(t,l,i,v):plug(node(t,l),i,v)
 # Keep the warm gradient under the clavicle and protect the fingers under direct light.
 t=graph(obj('0972').data.materials[0])
 n,c,x,y=start(t)
 val=add(t,'RGBToBW','肌肤亮度',x-452,y);plug(val,0,c)
 weight=ramp(t,'高光保护',val.outputs[0],.515,.805,1.,.025,x-226,y)
 plug(n,0,mix(t,'MULTIPLY','肩颈与四肢暖色补光',weight,c,(1.326,1.349,1.147,1),x,y))
 # Recover the satin crease on the white dress without changing the woven texture.
 dress=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 for m in [dress.data.materials[0],obj('0935').data.materials[0],obj('0936').data.materials[0],next(o for o in s.objects if o.name.startswith('S1 / 白裙折边') and not o.hide_render).data.materials[0]]:
  t=graph(m);n,c,x,y=start(t)
  facing=add(t,'LayerWeight','褶面转折',x-440,y)
  v=ramp(t,'边褶冷灰',facing.outputs[1],.01,.65,0.,1.,x-210,y)
  tint=mix(t,'MIX','柔缎 · 映色',v,(.856,.781,.787,1),(.73,.68,.745,1),x,y)
  plug(n,0,mix(t,'MULTIPLY','保留织纹与贴合影',1.,c,tint,x+210,y))
 for k in ('0948','0949','0950'):
  t=graph(obj(k).data.materials[0]);n,c,x,y=start(t)
  rgb=(1.19,1.125,1.035,1.) if k=='0950' else (1.54,1.365,1.084,1.)
  val=add(t,'RGBToBW','饰带原色',x-450,y);plug(val,0,c)
  w=ramp(t,'保护靛蓝纹饰',val.outputs[0],.048,.275,0.,1.,x-210,y)
  plug(n,0,mix(t,'MULTIPLY','月白飘带',w,c,rgb,x,y))
 for m in sorted({m for o in s.objects if o.type=='MESH' and not o.hide_render for m in o.data.materials if m and m.name.startswith('V54.1 · 银缎 / ')},key=lambda m:m.name):
  t=graph(m)
  for key,i,val in [('反射下沿',1,.064),('反射下沿',2,.143),('反射上沿',1,.336),('反射上沿',2,.461),('环境亮度',1,.552),('受光高光',2,(1.12,1.061,1.028,1.)),('定向高光',1,.956),('定向高光',4,.881),('保留实际灯光',0,.137)]:
   setval(t,key,i,val)

  n,c,x,y=start(t)
  grazing=ramp(t,'银边',node(t,'观察夹角').outputs[1],.07,.53,.899,0.,x-220,y)
  edge=mix(t,'MIX','切面反射',grazing,c,(1.1,1.058,1.02,1),x,y)
  lower=ramp(t,'下方反射板',node(t,'天际方向').outputs[1],-.53,-.292,.404,0.,x-220,y-345)
  plug(n,0,mix(t,'MIX','下方补银',lower,edge,(.937,.785,.757,1),x+215,y))
 # Private copy of the thin-film group, with angle-dependent lilac to cyan reflections.
 tr=graph(obj('0612').data.materials[0]);g=next(z for z in tr.nodes if z.type=='GROUP')
 t=g.node_tree.copy();t.name='554 · 光羽偏光';g.node_tree=t
 n,c,x,y=start(t)
 w=node(t,'视线与薄膜夹角').outputs[0]
 grad=mix(t,'MIX','偏光渐层',w,(1.08,.758,1.121,1),(.813,1.112,1.115,1),x-223,y)

 tex=add(t,'TexCoord','羽片固有坐标',x-658,y-382)
 sep=add(t,'SeparateXYZ','沿羽轴',x-442,y-382);plug(sep,0,tex.outputs['Generated'])
 tip=ramp(t,'冷色羽尖',sep.outputs[2],.072,.52,1.,0.,x-223,y-382)
 cyan=mix(t,'MIX','青蓝过渡',tip,grad,(.832,1.04,1.16,1),x,y-382)
 plug(n,0,mix(t,'MULTIPLY','羽尖偏色',1.,c,cyan,x+215,y))
 print('L1 textile pass',len(edited),sorted(m.name for m in edited),flush=True)
 update()
apply554textile()
del apply554textile
