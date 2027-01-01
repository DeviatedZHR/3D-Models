"""A temporary Cycles studio. Camera-only backdrop and foot contact. No effect on asset lighting."""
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
  bg=mix((.196,.247,.373,1),(.038,.052,.099,1),ramp(r,0.,.79))
  bg=mix(bg,(.395,.404,.495,1),ramp(sep.outputs[1],.38,-.24))
  if name=='sky':
   old=next(o for o in nt.nodes if o.type=='OUTPUT_WORLD' and o.is_active_output)
   prev=old.inputs[0].links[0].from_socket
   sky=n('Background');setv(sky,0,bg)
   q=n('MixShader');setv(q,0,n('LightPath').outputs['Is Camera Ray']);setv(q,1,prev);setv(q,2,sky.outputs[0])
   setv(old,0,q.outputs[0])
  else:
   pt=n('NewGeometry').outputs['Position']
   wide=vec('DISTANCE',vec('MULTIPLY',pt,(1.02,1.36,0)),(.094,.094,0))
   shade=op('MULTIPLY',ramp(wide,.64,.02),.29)
   for shoe in shoes:
    dx,dy=shoe
    u=vec('DISTANCE',vec('MULTIPLY',pt,(1.38,.87,0)),(1.38*dx,.87*dy,0))
    shade=op('ADD',shade,op('MULTIPLY',ramp(u,.18,.012),.33))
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
 m=bpy.data.meshes.new('Floor');m.from_pydata([(a,b,floor-.00008) for a,b in [(-3,-3),(3,-3),(3,3),(-3,3)]],[],[(0,1,2,3)])
 ob=bpy.data.objects.new('Studio',m);s.collection.objects.link(ob)
 for k in ('shadow','diffuse','glossy','transmission','volume_scatter'):setattr(ob,'visible_'+k,False)
 material=bpy.data.materials.new('Stage');material.use_nodes=True;m.materials.append(material)
 material.node_tree.nodes.clear();build(material.node_tree,'floor')
 print('foot plane',floor,shoes,flush=True)
studio()
