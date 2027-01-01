import bpy,json,math
from pathlib import Path
class Graph:
 def __init__(self,label,inputs=(),out='Color'):
  t=self.t=bpy.data.node_groups.new(label,'ShaderNodeTree')
  t.interface.new_socket(name='结果' if out=='Color' else '羽面',in_out='OUTPUT',socket_type='NodeSocket'+out)
  for name,kind in inputs:
   t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocket'+kind)
  self.i=self.nd('NodeGroupInput').outputs
  l=self.nd('ShaderNodeGroup','灯光轴');l.node_tree=bpy.data.node_groups['34 · 光照方向']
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
def skin(face):
 g=Graph('34 · 颊面光影与鼻侧半影' if face else '34 · 肤色与接触影',[('原彩','Color')])
 m=g.math;v=g.vec;mix=g.mix;f=g.ramp
 geo=g.geo; P=geo['Position'];N=geo['Normal'];L=g.d
 light=g.split(L);x,y,z=g.split(P);kx=light[0]
 if face:
  ell=v('NORMALIZE',v('MULTIPLY',v('SUBTRACT',P,(0,.010,1.531)),(11.3,10.3,7.8)) ,None,'面颊连续法线')
  norm=v('NORMALIZE',mix(.12,ell,N,'MIX','局部法线参与量'))
  bound=m('SUBTRACT',.091,m('MULTIPLY',.089,m('POWER',m('ABSOLUTE',kx),1.65)))
  def stripe(q,cen,w):
   return f(m('ABSOLUTE',m('SUBTRACT',q,cen)),w,0)
  cut=m('SUBTRACT',bound,m('MULTIPLY',.006,stripe(z,1.51,.029)))
  cut=m('SUBTRACT',cut,m('MULTIPLY',.012,stripe(z,1.427,.036)))
  D=m('ADD',cut,m('MULTIPLY',x,m('SIGN',kx)),'侧脸明暗界线 · 有符号距离')
  key=f(D,-.009,.009,0,1,'脸侧半影宽度')
  diff=v('DOT_PRODUCT',norm,L)
  shade=m('ADD',m('MULTIPLY',.56,key),m('MULTIPLY',.44,f(diff,-.24,.225)))
  tint=mix(shade,(.862,.757,.8,1),(1.043,1.048,1.038,1),'MIX','颊面 · 冷暖二分')
  tint=mix(f(diff,.33,.78),tint,(1.018,1.02,1.014,1),'MULTIPLY','额头柔亮')
  # Nose cast shadow follows key sign and azimuth, independent of camera
  d=m('ADD',x,m('MULTIPLY',kx,.0088))
  patch=m('MULTIPLY',stripe(d,0,.007),stripe(z,1.478,.011))
  tint=mix(patch,tint,(.956,.899,.894,1),'MULTIPLY','鼻下色温')
  highlight=m('MULTIPLY',stripe(m('SUBTRACT',x,m('MULTIPLY',kx,.0035)),0,.0038),stripe(z,1.486,.013))
  tint=mix(highlight,tint,(1.053,1.055,1.033,1),'MULTIPLY','鼻梁反射')
 else:
  diff=v('DOT_PRODUCT',N,L)
  shade=f(diff,-.16,.125)
  tint=mix(shade,(.916,.84,.865,1),(1.059,1.071,1.08,1),'MIX','关节冷暖过渡')
  tint=mix(f(diff,.36,.67),tint,(1.026,1.038,1.045,1),'MULTIPLY','反射亮部')
 a=g.nd('ShaderNodeAmbientOcclusion','短程接触 · 米');a.samples=4;a.inputs['Distance'].default_value=.008 if face else .013
 occ=m('SUBTRACT',1.,a.outputs['AO'])
 tint=mix(occ,tint,(.934,.882,.894,1) if face else (.856,.799,.828,1),'MULTIPLY','眼窝与衣缘接触' if face else '布面接触')
 # Grazing band narrows in key-facing areas
 view=m('ABSOLUTE',v('DOT_PRODUCT',N,geo['Incoming']))
 width=m('ADD',.14,m('MULTIPLY',.13,m('SUBTRACT',1.,shade)))
 ink=f(view,width,.024,0,.46 if face else .6,'变宽暗缘')
 c=mix(1,g.i[0],tint,'MULTIPLY','继承肤色和妆面')
 c=mix(ink,c,(.70,.54,.587,1),'MULTIPLY','暖色细缘')
 return g.finish(c)
def iris():
 g=Graph('34 · 角膜反射与透光',[('虹膜','Color'),('双眼同向 UV','Vector')])
 v=g.vec;m=g.math;mix=g.mix;f=g.ramp
 X,Y,_=g.split(g.i[1]);kx,_,kz=g.split(g.d)
 cx=m('ADD',.50,m('MULTIPLY',kx,.334));cy=m('ADD',.572,m('MULTIPLY',kz,.104))
 def glint(x,y,w,h,ax,ay):
  a=m('MULTIPLY',m('SUBTRACT',m('SUBTRACT',X,x),ax),1/w)
  b=m('MULTIPLY',m('SUBTRACT',m('SUBTRACT',Y,y),ay),1/h)
  return f(m('ADD',m('MULTIPLY',a,a),m('MULTIPLY',b,b)),1,.095)
 c=mix(glint(cx,cy,.088,.039,0,0),g.i[0],(.364,.452,.737,1),'ADD','主光 · 角膜弧')
 c=mix(glint(cx,cy,.039,.023,0,0),c,(1.17,1.20,1.27,1),'MIX','镜点')
 c=mix(glint(cx,cy,.018,.012,-.076,.043),c,(.88,.91,1.17,1),'MIX','次级镜点')
 depth=f(Y,.46,.15,.016,.084,'下半部透光')
 c=mix(depth,c,(.39,.73,1.21,1),'MULTIPLY','薄蓝折射')
 return g.finish(c)
def wings():
 g=Graph('34 · 光羽层间透射',[('羽色','Color')],'Shader')
 v=g.vec;m=g.math;mix=g.mix;f=g.ramp
 N=g.geo['Normal'];I=g.geo['Incoming']
 fres=m('ABSOLUTE',v('DOT_PRODUCT',N,I))
 edge=f(fres,.89,.12,0,1,'视线与薄膜夹角')
 half=v('NORMALIZE',v('ADD',I,g.d))
 k=m('ABSOLUTE',v('DOT_PRODUCT',N,half))
 c=mix(edge,g.i[0],(.783,1.116,1.216,1),'MULTIPLY','蓝绿掠射光')
 c=mix(f(k,.38,.82,.22,0),c,(.471,.28,.923,1),'MIX','背侧浅紫')
 c=mix(f(k,.85,.988,0,.39),c,(.966,.982,1.16,1),'MIX','窄面反射')
 c=mix(m('MULTIPLY',g.rim,f(fres,.27,.035,0,.55)),c,(.546,.897,1.023,1),'ADD','薄边透光')
 a=g.nd('ShaderNodeEmission','干涉底色');g.set(a.inputs[0],c)
 b=g.nd('ShaderNodeBsdfTransparent','透射')
 d=g.nd('ShaderNodeMixShader','双面介质')
 g.set(d.inputs[0],f(fres,.92,.09,.78,.97,'遮盖率'));g.set(d.inputs[1],b.outputs[0]);g.set(d.inputs[2],a.outputs[0])
 return g.finish(d.outputs[0])
def apply(s):
 mats=json.loads((Path(__file__).resolve().parents[1]/'inventory.json').read_text('utf8'))
 cache={};results={}
 fs=skin(True);bs=skin(False);eye=iris();film=wings()
 for idx,title in [(4,'肤色 · 身体'),(5,'肌肤 · 软分界'),(6,'虹膜 · 月白琥珀'),(8,'鼻线 · 暖影'),(11,'巩膜 · 天光'),(16,'轮廓 · 颏缘'),(30,'光羽 · 偏光薄膜'),(31,'羽脉 · 蓝紫'),(32,'刃口 · 霜'),(33,'羽脉 · 青蓝'),(34,'肤色 · 手掌'),(37,'肤色 · 双腿')]:
  src=bpy.data.materials[mats[str(idx)][0]];mat=src.copy();mat.name='34 · '+title
  names=[]
  for o in s.objects:
   if o.type not in ('MESH','CURVE') or o.hide_render:continue
   for j,sl in enumerate(o.material_slots):
    if sl.material!=src:continue
    assert len(o.users_scene)==1,(o.name,len(o.users_scene))
    if o.data.users>1:sl.link='OBJECT'
    sl.material=mat;names.append(o.name)
  assert len(names)==mats[str(idx)][2],(idx,len(names),mats[str(idx)][2])
  tr=mat.node_tree;nodes=tr.nodes;em=nodes['Emission'];out=nodes['Material Output']
  if idx in (4,5,6,30,34,37):
   group=nodes.new('ShaderNodeGroup')
   group.node_tree=fs if idx==5 else eye if idx==6 else film if idx==30 else bs
   group.label=group.node_tree.name;group.width=240
   socket=em.inputs[0].links[0].from_socket
   tr.links.new(socket,group.inputs[0])
   if idx==30:
    nodes.remove(em);tr.links.new(group.outputs[0],out.inputs[0])
   else:tr.links.new(group.outputs[0],em.inputs[0])
   group.location=(max([n.location.x for n in nodes if n!=group])+355,0)
   if idx==6:
    tr.links.new(nodes['Combine XYZ'].outputs[0],group.inputs[1])
    nodes['Mix (Legacy).028'].inputs[2].default_value=(.53,.57,.76,1)
    for j,x in enumerate([.57,.845]):nodes['Map Range.026'].inputs[j+1].default_value=x
    for j in ['008','009']:
     n=nodes['Math.'+j];n.inputs[1].default_value*=.93
    nodes['Mix (Legacy).013'].inputs[2].default_value=(.021,.020,.096,1)
    nodes['Map Range.025'].inputs[1].default_value=.423
    nodes['Map Range.025'].inputs[2].default_value=.489
   if idx!=30:em.location=(group.location.x+305,0)
   if nodes.get('Add Shader'):nodes['Add Shader'].location=(group.location.x+536,0)
   out.location=(group.location.x+774,0)
  elif idx==11:
   nodes['Mix (Legacy)'].inputs[2].default_value=(.683,.663,.792,1)
   nodes['Mix (Legacy).001'].inputs[2].default_value=(.46,.461,.693,1)
   nodes['Mix (Legacy).003'].inputs[0].default_value=.118
  elif idx==8:em.inputs[0].default_value=(.252,.084,.091,1)
  elif idx==16:em.inputs[0].default_value=(.242,.081,.098,1)
  else:
   em.inputs[0].default_value={31:(.126,.144,.512,1),32:(.815,.915,1.086,1),33:(.241,.806,.954,1)}[idx]
   t=nodes.new('ShaderNodeBsdfTransparent');t.location=(-160,-240)
   switch=nodes.new('ShaderNodeMixShader');switch.inputs[0].default_value={31:.91,32:.78,33:.81}[idx]
   tr.links.new(t.outputs[0],switch.inputs[1]);tr.links.new(em.outputs[0],switch.inputs[2]);tr.links.new(switch.outputs[0],out.inputs[0])
   em.location=(-160,0);switch.location=(72,0);out.location=(325,0)
  results[mat.name]=dict(source=src.name,slots=len(names))
 return results
