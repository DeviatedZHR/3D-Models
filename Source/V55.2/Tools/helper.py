def find(items,start):return next(n for n in items if n.name.startswith(start))
def label(nt,title):return next(n for n in nt.nodes if n.label==title)
def group(nt,start):return next(n for n in nt.nodes if n.type=='GROUP' and n.node_tree.name.startswith(start))
def mat(k,j):return obj(k).data.materials[j]
def tree(k,j):return mat(k,j).node_tree
def node(t,typ,title,x,y):
 n=t.nodes.new('ShaderNode'+typ);n.label=title;n.location=(x,y);n.width=177;return n
def seti(n,i,v):
 if isinstance(v,bpy.types.NodeSocket):n.id_data.links.new(v,n.inputs[i])
 else:
  assert not n.inputs[i].is_linked,(n.label,i)
  n.inputs[i].default_value=v
def arithmetic(t,op,title,a,b,x,y):
 n=node(t,'Math',title,x,y);n.operation=op;seti(n,0,a);seti(n,1,b);return n.outputs[0]
def c3(a,b,c):return (a,b,c,1)
# Blender 5.3. Deltas over H2 only. All gradients are surface, light or view based.
def gg(prefix):return find(bpy.data.node_groups,'55 · '+prefix)
hair=gg('银白发束');head=gg('头部光向');cheek=gg('面部光影');iris=gg('虹膜')
def param(t,l,idx,v):seti(label(t,l),idx,v)
class Layer:
 def __init__(self,t,x,y):
  self.t=t;self.x=x;self.y=y
 def n(self,k,title,col,row=0):
  return node(self.t,k,title,self.x+col*232,self.y-row*330)
 def op(self,k,a,b,title,col,row=0):
  n=self.n('Math',title,col,row);n.operation=k;seti(n,0,a);seti(n,1,b);return n.outputs[0]
 def ramp(self,x,a,b,c,d,title,col,row=0):
  n=self.n('MapRange',title,col,row);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for i,v in enumerate((x,a,b,c,d)):seti(n,i,v)
  return n.outputs[0]
 def mix(self,k,mask,color,tint,title,col,row=0):
  n=self.n('MixRGB',title,col,row);n.blend_type=k
  for i,v in enumerate((mask,color,tint)):seti(n,i,v)
  return n.outputs[0]
 def out(self,color):
  n=next(n for n in self.t.nodes if n.type=='GROUP_OUTPUT')
  n.location=(color.node.location.x+260,color.node.location.y);seti(n,0,color)
def drv(socket,variables,expr):
 d=socket.driver_add('default_value').driver
 d.type='SCRIPTED'
 for key,source,path in variables:
  v=d.variables.new();v.type='SINGLE_PROP';v.name=key
  if isinstance(source,bpy.types.Key):v.targets[0].id_type='KEY'
  v.targets[0].id=source;v.targets[0].data_path=path
 d.expression=expr;assert d.is_simple_expression
def axis(o,i,j):return (o,'matrix_world[%d][%d]'%(i,j))
