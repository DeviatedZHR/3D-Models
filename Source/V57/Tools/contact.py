"""Fade the knee-supported fold where fingers already press down on the fabric.
All cloth panels receive the same continuous pressure field in rig space."""
def palm_pressure(g):
 import bpy
 def node(kind,x,y,name):
  n=g.nodes.new(kind);n.location=(x,y);n.label=name;n.width=176
  return n
 def ln(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 src=next(n for n in g.nodes if n.label=='体表坐标')
 v=next(n for n in g.nodes if n.label=='膝盖顶起前摆')
 w=v.inputs['Scale'].links[0].from_socket
 p=node('GeometryNodeInputPosition',4600,4350,'衣料接触点')
 for i,index in enumerate([697,2034]):
  y=4500-490*i
  a=node('GeometryNodeSampleIndex',4850,y,'左手指腹' if i==0 else '右手指腹')
  a.data_type='FLOAT_VECTOR';a.domain='POINT'
  ln(a,'Geometry',src.outputs['Geometry']);ln(a,'Index',index);ln(a,'Value',p.outputs[0])
  t=node('ShaderNodeVectorMath',5070,y,'指尖距离');t.operation='DISTANCE'
  ln(t,0,p.outputs[0]);ln(t,1,a.outputs[0])
  ramp=node('ShaderNodeMapRange',5290,y,'指腹压向裙面');ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
  for j,x in enumerate([t.outputs['Value'],.032,.058,0.,1.]):ln(ramp,j,x)
  n=node('ShaderNodeMath',5510+i*220,y,'承托范围');n.operation='MULTIPLY'
  ln(n,0,w);ln(n,1,ramp.outputs[0]);w=n.outputs[0]
 v.location=(5950,2450);ln(v,'Scale',w)
 return dict(landmarks=[697,2034],distance_mm=[32,58])
