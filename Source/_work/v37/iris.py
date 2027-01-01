import bpy,json,math
from pathlib import Path
class Graph:
 def __init__(self,label,inputs=(),out='Color'):
  t=self.t=bpy.data.node_groups.new(label,'ShaderNodeTree')
  t.interface.new_socket(name='结果' if out=='Color' else '羽面',in_out='OUTPUT',socket_type='NodeSocket'+out)
  for name,kind in inputs:
   t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
  self.i=self.nd('NodeGroupInput').outputs
  l=self.nd('ShaderNodeGroup','灯光轴');l.node_tree=bpy.data.node_groups['37 · 头部光向']
  self.d=l.outputs[0];self.rim=l.outputs[1]
  self.geo=self.nd('ShaderNodeNewGeometry','表面坐标').outputs
 def nd(self,t,label=''):
  n=self.t.nodes.new(t);n.label=label;n.width=182;return n
 def set(self,a,b):
  if isinstance(b,bpy.types.NodeSocket):self.t.links.new(b,a)
  else:a.default_value=b
 def math(self,op,a,b=0,name=''):
  n=self.nd('ShaderNodeMath',name);n.operation=op;self.set(n.inputs[0],a);self.set(n.inputs[1],b);return n.outputs[0]
 def vec(self,op,a,b=None,name=''):
  n=self.nd('ShaderNodeVectorMath',name);n.operation=op;self.set(n.inputs[0],a)
  if b!=None:self.set(n.inputs[1],b)
  return n.outputs[1 if op in ('DOT_PRODUCT','LENGTH') else 0]
 def split(self,a):
  n=self.nd('ShaderNodeSeparateXYZ');self.set(n.inputs[0],a);return n.outputs
 def ramp(self,a,x,y,low=0,high=1,name=''):
  n=self.nd('ShaderNodeMapRange',name);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for i,c in enumerate((a,x,y,low,high)):self.set(n.inputs[i],c)
  return n.outputs[0]
 def mix(self,t,a,b,mode='MIX',name=''):
  n=self.nd('ShaderNodeMixRGB',name);n.blend_type=mode
  for i,c in enumerate((t,a,b)):self.set(n.inputs[i],c)
  return n.outputs[0]
 def finish(self,res):
  n=self.nd('NodeGroupOutput');self.set(n.inputs[0],res)
  dep={}
  def depth(u,k):
   if dep.get(u,-1)>=k:return
   dep[u]=k
   for i in u.inputs:
    for l in i.links:depth(l.from_node,k+1)
  depth(n,0)
  rows={}
  for u,j in dep.items():
   r=rows.get(j,0)
   u.location=(0-248*j,-r)
   rows[j]=r+(430 if u.type=='NEW_GEOMETRY' else 310 if u.type=='MAP_RANGE' else 250)
  for u in list(self.t.nodes):
   if u not in dep:self.t.nodes.remove(u)
  return self.t
def apply(s,ctrl):
 f=s.objects['S_actor_endminf_face_01_lod0']
 g=Graph('37 · 琉璃与琥珀 · 睑影与镜点',[('底色','Color'),('双眼同向 UV','Vector')])
 m=g.math;mix=g.mix;r=g.ramp
 def prop(k,mode):
  n=g.nd('ShaderNodeValue',k);d=n.outputs[0].driver_add('default_value').driver
  var=d.variables.new();var.name='u';t=var.targets[0];t.id=ctrl;t.data_path='["'+k+'"]';d.expression=mode;return n.outputs[0]
 X,Y,_=g.split(g.i[1]);kx,ky,kz=g.split(g.d)
 gx=prop('gazeX','u');gy=prop('gazeY','u');b=prop('blink','u')
 def offset(x,*pairs):
  for y,z in pairs:x=m('ADD',x,m('MULTIPLY',y,z))
  return x
 tx=offset(.50,(kx,.302),(gx,-.116));ty=offset(.563,(kz,.129),(gy,-.084))
 def lens(dx,dy,w,h):
  a=m('MULTIPLY',m('SUBTRACT',X,offset(tx,(1,dx))),1/w)
  z=m('MULTIPLY',m('SUBTRACT',Y,offset(ty,(1,dy))),1/h)
  return r(m('ADD',m('MULTIPLY',a,a),m('MULTIPLY',z,z)),1,.09)
 # The shadow of the upper lid moves with closure, independently from the pigment.
 t=offset(Y,(gy,.076),(b,.507));c=g.i[0]
 c=mix(r(t,.530,.853,.00,.68,'上睑透射带'),c,(.710,.751,.923,1),'MULTIPLY','瞳面折光')
 c=mix(r(t,.40,.117,0,.154,'月白下缘'),c,(.965,.990,1.188,1),'MULTIPLY','下缘亮部')
 power=r(ky,.64,-.42,.33,1,'前侧入光')
 c=mix(m('MULTIPLY',lens(0,0,.096,.047),power),c,(.365,.449,.731,1),'ADD','水面')
 c=mix(m('MULTIPLY',lens(0,0,.047,.028),power),c,(1.20,1.28,1.33,1),'MIX','主镜点')
 c=mix(m('MULTIPLY',lens(.060,.051,.021,.014),power),c,(1.0,1.014,1.138,1),'MIX','侧镜点')
 c=mix(m('MULTIPLY',lens(-.077,-.318,.030,.029),power),c,(.26,.19,.143,1),'ADD','暖反射')
 tr=f.data.materials[1].node_tree;ns=tr.nodes;ns['Group'].node_tree=g.finish(c);ns['Group'].label=g.t.name
 for k,v in [('008',.82),('009',.91),('019',.42),('017',.74),('022',.72)]:ns['Math.'+k].inputs[1].default_value*=v
 ns['Mix (Legacy).013'].inputs[2].default_value=(.023,.020,.105,1)
 ns['Mix (Legacy).028'].inputs[2].default_value=(.418,.452,.702,1)
 ns['Map Range.025'].inputs[1].default_value=.420
 ns['Map Range.025'].inputs[2].default_value=.482
 ns['Mix (Legacy).029'].inputs[1].default_value=(.077,.068,.281,1)
 ns=f.data.materials[6].node_tree.nodes
 ns['Mix (Legacy)'].inputs[2].default_value=(.659,.640,.752,1)
 ns['Mix (Legacy).001'].inputs[2].default_value=(.40,.382,.608,1)
 ns['Mix (Legacy).003'].inputs[0].default_value=.075
 for i,col,a in [(0,(.035,.025,.098,1),.22),(1,(.080,.065,.275,1),.36),(2,(.972,.929,1.12,1),.33),(6,(.323,.326,.676,1),.28)]:
  t=s.objects['眼睫 · 13 .R'].data.materials[i].node_tree
  em=t.nodes['Emission'];src=em.inputs[0].links[0].from_socket
  n=t.nodes.new('ShaderNodeMixRGB');n.label='37 · 靛紫与霜银';n.location=em.location.copy()
  em.location.x+=275;t.nodes['Material Output'].location.x+=275
  n.inputs[0].default_value=a;n.inputs[2].default_value=col;t.links.new(src,n.inputs[1]);t.links.new(n.outputs[0],em.inputs[0])
 return {'specular':g.t.name,'lashSlots':[0,1,2,6]}
