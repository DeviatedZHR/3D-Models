"""A temporary Cycles studio. Camera-only backdrop and foot contact. No effect on asset lighting."""
shaders={}
def update_footlights():
 pos=[]
 for k in ('0962','0964'):
  ob=evaluate(obj(k));v=[ob.matrix_world@p.co for p in ob.data.vertices]
  z=min(u.z for u in v);v=[u for u in v if u.z<z+.042]
  center=sum(v,Vector())/len(v)
  pos.append(center)
  shaders[k][0].default_value=(1.38*center.x,.87*center.y,0.)
  shaders[k][1].default_value=.31*math.exp(-max(z,0)/.038)
 c=(pos[0]+pos[1])*.5
 shaders['position'].default_value=(1.02*(c.x+.068),1.34*(c.y+.095),0.)
def studio():
 def build(nt,name):
  def setv(n,i,v):
   if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,n.inputs[i])
   else:n.inputs[i].default_value=v
  def n(typ):return nt.nodes.new('ShaderNode'+typ)
  def op(operation,u,v):
   q=n('Math');q.operation=operation;setv(q,0,u);setv(q,1,v);return q.outputs[0]
  def vec(operation,u,v):
   q=n('VectorMath');q.operation=operation;setv(q,0,u);setv(q,1,v);return q.outputs['Value' if operation=='DISTANCE' else 'Vector']
  def mix(c,d,f):
   q=n('MixRGB');setv(q,0,f);setv(q,1,c);setv(q,2,d);return q.outputs[0]
  def ramp(u,a,b):
   q=n('MapRange');q.interpolation_type='SMOOTHERSTEP'
   for k,v in enumerate((u,a,b,0.,1.)):setv(q,k,v)
   return q.outputs[0]
  win=n('TexCoord').outputs['Window'];sep=n('SeparateXYZ');setv(sep,0,win)
  r=vec('DISTANCE',vec('MULTIPLY',win,(.72,1,0)),(.38,.49,0))
  bg=mix((.199,.294,.468,1),(.011,.021,.068,1),ramp(r,0.,.79))
  bg=mix(bg,(.52,.50,.57,1),ramp(sep.outputs[1],.38,-.24))
  # The distant lights only affect camera rays. Larger and smaller out-of-focus points.
  vref=n('TexCoord').outputs['Window']
  west=vec('DISTANCE',vec('MULTIPLY',vref,(.81,1,0)),(.02,.42,0))
  east=vec('DISTANCE',vec('MULTIPLY',vref,(.81,1,0)),(.79,.73,0))
  bg=mix((.115,.216,.353,1),(.008,.016,.057,1),ramp(r,.07,.71))
  bg=mix(bg,(.204,.115,.255,1),op('MULTIPLY',ramp(east,.6,0.),.48))
  bg=mix(bg,(.091,.37,.56,1),op('MULTIPLY',ramp(west,.36,.0),.53))
  bg=mix(bg,(.393,.401,.488,1),ramp(sep.outputs[1],.46,-.22))
  from random import Random
  rng=Random(204)
  for j in range(38):
   x=rng.uniform(-.02,.83);y=rng.uniform(.32,1.03)
   if x>.195 and x<.602 and y<.89:continue
   z=rng.uniform(.002,.016) if j%3 else rng.uniform(.014,.037)
   d=vec('DISTANCE',vec('MULTIPLY',vref,(.81,1,0)),(x,y,0.))
   w=op('MULTIPLY',ramp(d,z*1.4,z*.5),(.045 if z>.013 else .09)*rng.uniform(.3,2.1))
   bg=mix(bg,(.63,.80,1.,1)if j%3 else(1.,.65,.34,1),w)
  if name=='sky':
   old=next(o for o in nt.nodes if o.type=='OUTPUT_WORLD' and o.is_active_output)
   prev=old.inputs[0].links[0].from_socket
   sky=n('Background');setv(sky,0,bg)
   q=n('MixShader');setv(q,0,n('LightPath').outputs['Is Camera Ray']);setv(q,1,prev);setv(q,2,sky.outputs[0])
   setv(old,0,q.outputs[0])
  else:
   pt=n('NewGeometry').outputs['Position']
   wide=vec('DISTANCE',vec('MULTIPLY',pt,(1.02,1.34,0)),(.094,.094,0))
   shaders['position']=wide.node.inputs[1]
   def circle(x,y,a,b,opacity):
    dst=vec('DISTANCE',vec('MULTIPLY',pt,(1.,1.,0)),(x,y,0))
    edge=op('MULTIPLY',ramp(dst,a-.003,a),ramp(dst,b+.003,b))
    return op('MULTIPLY',edge,opacity)
   edge=op('ADD',circle(0.,.073,.525,.534,.35),circle(0.,.073,.560,.563,.45))
   edge=op('ADD',edge,circle(0.,.073,1.412,1.425,.23))
   edge=op('ADD',edge,circle(0.,.073,1.470,1.474,.27))
   edge=op('MULTIPLY',edge,ramp(wide,1.37,.34))
   bg=mix(bg,(.81,.76,.65,1),edge)
   shade=op('MULTIPLY',ramp(wide,.64,.02),.29)
   # Soft floor guides stay world-fixed. They provide a foot-lock reference in motion.
   phase=n('SeparateXYZ');setv(phase,0,pt)
   dist=n('Math');dist.operation='SINE';setv(dist,0,op('MULTIPLY',phase.outputs[1],math.pi/.75))
   pulse=n('Math');pulse.operation='ABSOLUTE';setv(pulse,0,dist.outputs[0])
   inlay=op('MULTIPLY',ramp(pulse.outputs[0],.033,.003),ramp(wide,1.93,.43))
   bg=mix(bg,(.62,.70,.91,1),op('MULTIPLY',inlay,.157))
   for code,shoe in zip(('0962','0964'),shoes):
    dx,dy=shoe
    u=vec('DISTANCE',vec('MULTIPLY',pt,(1.38,.87,0)),(1.38*dx,.87*dy,0))
    alpha=op('MULTIPLY',ramp(u,.187,.012),.33)
    shaders[code]=(u.node.inputs[1],alpha.node.inputs[1])
    shade=op('ADD',shade,alpha)
   ao=n('AmbientOcclusion');setv(ao,'Distance',.135);ao.samples=6
   occ=op('SUBTRACT',1.,ao.outputs['AO']);shade=op('ADD',shade,op('MULTIPLY',occ,.77))
   emit=n('Emission');setv(emit,0,mix(bg,(.013,.018,.049,1),shade))
   out=n('OutputMaterial');setv(out,0,emit.outputs[0])
 shoes=[];floor=1.
 for k in ('0962','0964'):
  m=evaluate(obj(k));p=[m.matrix_world@v.co for v in m.data.vertices]
  floor=min(floor,min(v.z for v in p))
  shoes.append((sum(v.x for v in p)/len(p),.5*(min(v.y for v in p)+max(v.y for v in p))))
 s.world=s.world.copy();build(s.world.node_tree,'sky')
 m=bpy.data.meshes.new('Floor');m.from_pydata([(a,b,floor-.00008) for a,b in [(-16,-16),(16,-16),(16,16),(-16,16)]],[],[(0,1,2,3)])
 ob=bpy.data.objects.new('Studio',m);s.collection.objects.link(ob)
 for k in ('shadow','diffuse','glossy','transmission','volume_scatter'):setattr(ob,'visible_'+k,False)
 material=bpy.data.materials.new('Stage');material.use_nodes=True;m.materials.append(material)
 material.node_tree.nodes.clear();build(material.node_tree,'floor')
 print('foot plane',floor,shoes,flush=True)
studio()
