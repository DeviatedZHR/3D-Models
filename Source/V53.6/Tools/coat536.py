import bpy,numpy as np
def blur(o,mod,steps=2,factor=.55,scale=1.):
 ng=mod.node_group=mod.node_group.copy()
 nodes=ng.nodes;link=ng.links.new
 p=next(n for n in nodes if n.type=='SET_POSITION')
 field=p.inputs['Offset'].links[0].from_socket
 def add(t,x,y):
  n=nodes.new(t);n.location=(x,y);return n
 b=add('GeometryNodeBlurAttribute',815,130);b.data_type='FLOAT_VECTOR';b.inputs['Iterations'].default_value=steps
 link(field,b.inputs['Value'])
 m=add('ShaderNodeMix',1040,10);m.data_type='VECTOR';m.inputs[0].default_value=factor
 link(field,m.inputs[4]);link(b.outputs['Value'],m.inputs[5])
 q=add('ShaderNodeVectorMath',1210,0);q.operation='SCALE';q.inputs['Scale'].default_value=scale
 link(m.outputs[1],q.inputs[0]);link(q.outputs[0],p.inputs['Offset'])
 p.location=(1550,250);next(n for n in nodes if n.type=='GROUP_OUTPUT').location=(1790,250)
 return b,m,q
def configure(o):
 return [blur(o,m) for m in o.modifiers if m.type=='NODES' and m.name.startswith('V53.5')]
def apply(oo):
 o=oo['0940']
 guard=next(m for m in o.modifiers if m.name.endswith('手背净空'))
 blur(o,guard,4,.96,1.04)
 we=o.modifiers.new('V53.6 · 接缝焊合','WELD');we.merge_threshold=5.e-7;we.mode='ALL'
 o.modifiers.move(len(o.modifiers)-1,len(o.modifiers)-2)
 from pathlib import Path
 import kit535
 vg=o.vertex_groups.new(name='536 · 外衣折边')
 idx=np.load(Path(__file__).resolve().parents[1]/'Temp/coat_scope.npy')
 v=kit535.v[kit535.lab=='0940']
 for i in idx:
  x,y,z=v[i]
  w=.14 if z<1150 else (1. if abs(x)<91 and y<-95 else (.34 if y<-71 and z>1280 else (.57 if y<-24 else .71)))
  vg.add([int(i)],w,'REPLACE')
 m=o.modifiers.new('V53.6 · 局部折边松量','SMOOTH');m.vertex_group=vg.name;m.iterations=4;m.factor=.48

