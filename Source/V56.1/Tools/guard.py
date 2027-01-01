"""Shared extra ease across the original seven layers from signed knee travel relative to the pelvis."""
import bpy
def install_guard(s):
 def ob(k):
  return next(o for o in s.objects if o.name.startswith('K2 / '+k) or (k=='Dress' and o.name.startswith('B1 / Dress')))
 g=next(m.node_group for m in ob('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 out=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
 old=out.inputs[0].links[0].from_socket
 rows={}
 def node(t,i,lab=''):
  n=g.nodes.new(t);k=rows.get(i,0);rows[i]=k+1;n.location=(225*i,2900+330*k);n.width=183;n.label=lab
  return n
 def link(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 def math(op,i,x,y=None):
  n=node('ShaderNodeMath',i);n.operation=op;link(n,0,x)
  if y is not None:link(n,1,y)
  return n.outputs[0]
 def add(x,y,i):return math('ADD',i,x,y)
 def sub(x,y,i):return math('SUBTRACT',i,x,y)
 def mul(x,y,i):return math('MULTIPLY',i,x,y)
 def ramp(x,a,b,i,lab=''):
  n=node('ShaderNodeMapRange',i,lab);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for j,v in enumerate((x,a,b,0.,1.)):link(n,j,v)
  return n.outputs[0]
 def sep(x,i):
  n=node('ShaderNodeSeparateXYZ',i);link(n,0,x);return n.outputs
 r=next(n for n in g.nodes if n.label=='绑定空间')
 X,Y,Z=sep(r.outputs['Attribute'],1)
 A=math('ABSOLUTE',2,X);sign=math('SIGN',2,X)
 def center(lab):
  a,b=[sep(n.outputs[0],2)for n in list(g.nodes)if n.label==lab]
  return [mul(.5,add(a[j],b[j],3),4)for j in range(3)]
 c,l,r=map(center,('骨盆','左膝','右膝'))
 w=ramp(X,-.072,.072,2,'左右配重')
 def lerp(a,b,i):return add(a,mul(w,sub(b,a,i),i+1),i+2)
 # Medial crossover pulls the bias-cut outer hip seam inward, including the rear waistband.
 def stress(k,sg):
  span=mul(sub(k[0],c[0],5),sg,6)
  press=add(mul(.30,ramp(span,.075,.051,7,'内收'),8),mul(.70,ramp(span,.044,-.047,7,'交叉步'),8),9)
  aft=ramp(sub(k[1],c[1],5),.022,.084,7,'髋部后伸')
  return mul(math('MAXIMUM',10,press,mul(aft,.348,9)),ramp(sub(c[2],k[2],5),.212,.34,7,'直立步态'),11)
 a,b=stress(r,-1.),stress(l,1.)
 relief=math("MAXIMUM",14,lerp(a,b,11),mul(.226,math("MAXIMUM",11,a,b),12))
 band=mul(ramp(Z,.793,.914,4),ramp(Z,1.159,1.070,4),5)
 lateral=mul(ramp(A,.045,.10,5),band,6)
 gain=mul(lateral,relief,14)
 dx=mul(mul(sign,.0128,8),gain,15)
 rear=ramp(Y,-.044,.042,5,'前后褶')
 dy=mul(sub(mul(.013,rear,6),.004,7),gain,15)
 dz=mul(mul(.0026,rear,6),gain,15)
 # Both sides of the centre-front fold need clearance for a long reaching step.
 f=lerp(sub(c[1],r[1],5),sub(c[1],l[1],5),6)
 front=mul(ramp(f,.153,.205,9,'前伸'),mul(ramp(Y,-.040,-.10,5),ramp(Z,.95,.825,5),6),10)
 dy=sub(dy,mul(front,.006,11),16)
 v=node('ShaderNodeCombineXYZ',17,'R1 · 连续跨步松量')
 for i,x in enumerate((dx,dy,dz)):link(v,i,x)
 move=node('GeometryNodeSetPosition',23,'R1 · 衣层联动')
 link(move,'Geometry',old);link(move,'Offset',v.outputs[0]);out.location=(5700,100)
 link(out,0,move.outputs[0])
 return dict(group=g.name,relief_mm=[12.8,9.,2.6],front_mm=6.,new_nodes=sum(rows.values()))
