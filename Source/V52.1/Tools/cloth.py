import bpy,math,numpy as np
B=bpy.data
def color(hex):
 return tuple((((int(hex[k:k+2],16)/255+.055)/1.055)**2.4)for k in [0,2,4])+(1.,)
def quiet(mat,part):
 # Keep the PMX colour atlas and light ramps, remove V52 graphic and bump control links.
 m=mat.copy();m.name='V52.1 · '+part
 t=m.node_tree;n=t.nodes;l=t.links.new
 e=n.get('Emission');bs=n.get('Principled BSDF');a=n.get('Mix (Legacy).006')
 l(a.outputs[0],e.inputs['Color']);l(n.get('Image Texture').outputs[0],bs.inputs['Base Color'])
 mask=n.get('Fine warp & weft')
 bumps=[j for j in n if j.type=='BUMP']
 for node in bumps:
  node.inputs['Strength'].default_value=.115
  node.inputs['Distance'].default_value=.00017
  weave=next(q for q in n if q.label=='Woven underlay')
  l(weave.inputs[2].links[0].from_socket,node.inputs['Height'])
 bs.inputs['Sheen Weight'].default_value=.065
 bs.inputs['Roughness'].default_value=.66
 connected=set()
 def visit(q):
  if q.name in connected:return
  connected.add(q.name)
  for a in q.inputs:
   for b in a.links:visit(b.from_node)
 for q in n:
  if q.type=='OUTPUT_MATERIAL':visit(q)
 for q in list(n):
  if q.name not in connected:n.remove(q)
 assert not any(x.type=='TEX_IMAGE' and 'thread mask' in x.image.name for x in n)
 return m
def cloth(title,base,shadow,rough=.59,mix=.33,white=False):
 m=B.materials.new('V52.1 · '+title);m.diffuse_color=color(base);m.use_nodes=True
 t=m.node_tree;t.nodes.clear();l=t.links.new
 def nd(kind,x,y,label=''):
  n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=label;return n
 a=nd('BsdfPrincipled',680,-290,'细织面料');e=nd('Emission',690,170,'衣褶明暗')
 geo=nd('NewGeometry',-1350,420);dot=nd('VectorMath',-1130,420,'柔光方向');dot.operation='DOT_PRODUCT'
 l(geo.outputs['Normal'],dot.inputs[0]);dot.inputs[1].default_value=(-.36,-.52,.774)
 r=nd('MapRange',-914,420);r.inputs[1].default_value=-.85;r.inputs[2].default_value=.45
 l(dot.outputs['Value'],r.inputs[0])
 blend=nd('MixRGB',-655,420,'受光与背光');l(r.outputs[0],blend.inputs[0]);blend.inputs[1].default_value=color(shadow);blend.inputs[2].default_value=color(base)
 ao=nd('AmbientOcclusion',-940,32,'领下和层间暗部');ao.samples=4;ao.inputs['Distance'].default_value=.045
 dark=nd('MixRGB',-360,320,'贴合阴影');dark.blend_type='MULTIPLY';dark.inputs[0].default_value=.31 if white else .46
 l(blend.outputs[0],dark.inputs[1]);l(ao.outputs['Color'],dark.inputs[2]);out=dark.outputs[0]
 co=nd('TexCoord',-1350,-505);tex=nd('TexNoise',-1060,-485,'微织纹')
 l(co.outputs['Object'],tex.inputs[0]);tex.inputs['Scale'].default_value=680;tex.inputs['Detail'].default_value=1.8
 bump=nd('Bump',-672,-525);l(tex.outputs['Fac'],bump.inputs['Height'])
 bump.inputs['Distance'].default_value=.000095;bump.inputs['Strength'].default_value=.14
 l(bump.outputs[0],a.inputs['Normal']);a.inputs['Roughness'].default_value=rough;a.inputs['Sheen Weight'].default_value=.10 if white else .05
 a.inputs['Specular IOR Level'].default_value=.31 if white else .18
 if white:
  # Local projected hem on the raised collar, plus an extremely narrow fold edge at the asymmetric front pleat.
  uv=nd('UVMap',-1100,-870,'肩颈与褶面定位');uv.uv_map='Cut'
  sep=nd('SeparateXYZ',-860,-850);l(uv.outputs[0],sep.inputs[0])
  def profile(s,x,y,size):
   k=nd('Math',x,y);k.operation='ABSOLUTE';l(s,k.inputs[0])
   n=nd('MapRange',x+200,y);n.inputs[1].default_value=.00018;n.inputs[2].default_value=size;n.inputs[3].default_value=1.;n.inputs[4].default_value=0.
   l(k.outputs[0],n.inputs[0]);return n.outputs[0]
  h=profile(sep.outputs[0],-609,-900,.00145);b=profile(sep.outputs[1],-609,-1190,.0012)
  join=nd('Math',-180,-913);join.operation='MAXIMUM';l(h,join.inputs[0]);l(b,join.inputs[1])
  ink=nd('MixRGB',91,254,'低对比折缝');l(join.outputs[0],ink.inputs[0]);l(out,ink.inputs[1]);ink.inputs[2].default_value=color('918995');out=ink.outputs[0]
 l(out,e.inputs[0]);l(out,a.inputs['Base Color'])
 k=nd('MixShader',1010,185);k.inputs[0].default_value=mix;l(e.outputs[0],k.inputs[1]);l(a.outputs[0],k.inputs[2]);l(k.outputs[0],nd('OutputMaterial',1255,185).inputs[0])
 return m
def cutUV(me,pts,indices):
 x,y,z=pts.T
 collar=1.381-.008*(2/np.pi)*np.arcsin(np.cos(np.abs(x)*184.))
 # Raise the point at centre; only on front yoke.
 collar+=.007*np.exp(-((x/.017)**2))
 seam=(x-(.073-.12*(1.105-z)))
 q=np.stack([z-collar,seam],1)[indices]
 arr=pts[indices].mean(1)
 q[(arr[:,1]>-.010)|(arr[:,2]<1.334),:,0]=.20
 q[(arr[:,1]>-.084)|(arr[:,2]>1.12)|(arr[:,2]<.777),:,1]=.20
 uv=me.uv_layers.new(name='Cut',do_init=False)
 uv.data.foreach_set('uv',q.astype('f').ravel())
 me.uv_layers.active_index=0;me.uv_layers[0].active_render=True

