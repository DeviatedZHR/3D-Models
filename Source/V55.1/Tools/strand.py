"""Surface-locked calligraphic lines. Project hand-set guides in the reference pose just once.
Neither final shading nor playback uses the render camera to place these curves.
"""
def ribbon():
 import numpy as np
 from mathutils.bvhtree import BVHTree
 o=obj('0538');me=o.data;ev=evaluate(o);geo=ev.data
 geo.calc_loop_triangles();P=np.array([ev.matrix_world@v.co for v in geo.vertices])*1000.
 bvh=BVHTree.FromPolygons(P.tolist(),[p.vertices[:] for p in geo.loop_triangles],all_triangles=True)
 assert len(P)==len(me.vertices)
 # (ink, width in mm, Bezier handles). Negative ink = thin reflected strand.
 paths=[
  (.82,.54,[(274,106),(217,123),(190,197),(180,251)]),
  (.55,.33,[(207,151),(188,190),(184,228),(173,269)]),
  (.79,.48,[(217,166),(182,204),(175,310),(161,333)]),
  (.64,.42,[(272,127),(242,170),(233,247),(266,294)]),
  (.91,.49,[(315,112),(340,144),(359,259),(339,318)]),
  (.67,.46,[(358,158),(378,209),(381,288),(374,318)]),
  (.88,.49,[(343,130),(394,178),(414,241),(406,307)]),
  (.72,.45,[(305,80),(397,81),(432,194),(433,237)]),
  (.76,.48,[(231,104),(160,135),(128,249),(142,344)]),
  (.79,.47,[(159,178),(114,255),(139,344),(154,374)]),
  (.52,.38,[(135,181),(103,239),(91,289),(84,342)]),
  (.65,.48,[(134,215),(92,282),(88,409),(127,458)]),
  (.69,.5,[(428,200),(442,297),(421,350),(461,415)]),
  (.62,.42,[(477,225),(487,299),(522,360),(509,414)]),
  (-.95,1.23,[(286,104),(239,116),(219,188),(217,208)]),
  (-.87,1.14,[(304,111),(346,134),(351,231),(349,260)]),
  (-.90,1.12,[(228,112),(184,126),(133,236),(136,312)]),
  (-.95,1.1,[(96,251),(79,308),(67,387),(81,419)]),
  (-.98,1.15,[(354,98),(411,124),(420,195),(425,242)]),
  (-.94,.88,[(426,221),(420,342),(434,398),(399,483)]),
  (-.72,.94,[(463,232),(491,324),(555,397),(511,456)]),
 ]
 # Combine each brush into a local signed-distance attribute. Keep the emitter restricted to the original layer.
 x,y,z=P.T
 px=295+x*(655/362);py=327.5-(z-1539)*(655/362)
 def smooth(t):
  t=np.clip(t,0,1);return t*t*(3.-2.*t)
 m=bpy.data.node_groups.new('551 · 顺发丝笔触','ShaderNodeTree')
 m.interface.new_socket(name='横距 · 遮罩 · 半宽',in_out='INPUT',socket_type='NodeSocketVector')
 m.interface.new_socket(name='笔触',in_out='OUTPUT',socket_type='NodeSocketFloat')
 inp=m.nodes.new('NodeGroupInput');inp.location=(-600,0)
 L=Layer(m,-350,0);xyz=L.n('SeparateXYZ','发束局部距离',0);seti(xyz,0,inp.outputs[0])
 radius=L.op('ABSOLUTE',xyz.outputs[0],0.,'线心距离',1)
 core=L.ramp(radius,0.,xyz.outputs[2],1.,0.,'边缘羽化',2)
 tip=L.op('MULTIPLY',core,xyz.outputs[1],'发丝两端收尖',3)
 output=m.nodes.new('NodeGroupOutput');output.location=(615,0);seti(output,0,tip)
 # These groups are surface-native in Cycles, independent of view and object scale.
 t=bpy.data.node_groups.new('551 · 分束线与银丝','ShaderNodeTree')
 for k in ('分束','细银'):t.interface.new_socket(name=k,in_out='OUTPUT',socket_type='NodeSocketFloat')
 out=t.nodes.new('NodeGroupOutput');out.location=(2140,0)
 layer=Layer(t,-920,2070)
 sets=[[],[]];u=np.linspace(0.,1.,54);v=1.-u
 for j,(color,width,curve) in enumerate(paths):
  points=np.column_stack([v**3,3*v*v*u,3*v*u*u,u**3])@np.array(curve)
  sx,sy=points.T
  assert np.all(np.diff(sy)>0)
  depths=np.array([bvh.ray_cast(Vector(((a-295)*362/655,-300,1539+(327.5-b)*362/655)),Vector((0,1,0)))[0][1] if bvh.ray_cast(Vector(((a-295)*362/655,-300,1539+(327.5-b)*362/655)),Vector((0,1,0)))[0] else 1010 for a,b in points])
  valid=depths<900
  if not np.any(valid):raise ValueError(j)
  depth=np.interp(py,sy[valid],depths[valid])
  d=(px-np.interp(py,sy,sx))*362/655
  s0=np.interp(py,sy,u)
  slope=np.interp(py,sy,np.gradient(sx,sy))
  d/=np.sqrt(1+slope*slope)
  length=np.power(np.maximum(0.,np.sin(s0*math.pi)),.75)
  weight=smooth((19-abs(y-depth))/13)*length*abs(color)
  radius=width*(.30+.66*length)
  raw=np.stack((d,weight,radius),axis=1)
  name='F1.Silver.%02d'%j
  a=me.attributes.new(name=name,type='FLOAT_VECTOR',domain='POINT')
  a.data.foreach_set('vector',np.ascontiguousarray(raw,np.float32).ravel())
  text='发束 %02d · '%(j+1)+('暗线' if color>0 else '银线')
  att=layer.n('Attribute',text,0,j*.79);att.attribute_name=name
  g=t.nodes.new('ShaderNodeGroup');g.node_tree=m;g.label=text;g.width=188;g.location=(-650,2070-261*j)
  seti(g,0,att.outputs['Vector']);sets[int(color<0)].append(g.outputs[0])
 for j,values in enumerate(sets):
  depth=0
  while len(values)>1:
   tmp=[]
   for i in range(0,len(values),2):
    a=values[i]
    if i+1<len(values):
     b=values[i+1];a=layer.op('MAXIMUM',a,b,'分束叠加',3+depth,0)
     a.node.location.y=(a.node.inputs[0].links[0].from_node.location.y+b.node.location.y)*.5
    tmp.append(a)
   depth+=1;values=tmp
  seti(out,j,values[0])
 out.location=(790,140)
 nt=hair;L=Layer(nt,5230,-760)
 g=nt.nodes.new('ShaderNodeGroup');g.node_tree=t;g.label='551 · 头发局部笔触';g.location=(5230,-1460);g.width=213
 base=label(hair,'淡紫灰 · 层次线').outputs[0]
 a=L.mix('MULTIPLY',g.outputs[0],base,c3(.074,.047,.091),'发束隙线',1,1)
 w=L.op('MULTIPLY',g.outputs[1],label(nt,'外侧发束').outputs[0],'亮丝随遮挡',1,2)
 a=L.mix('SCREEN',w,a,c3(1.1,1.071,1.28),'丝缎留白',2,1)
 L.out(a)
 me.update();update()
ribbon()
