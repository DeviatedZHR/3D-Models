"""Extra ease at the loaded back of the armhole and its two facing corners."""
def install_overlap(s):
 import bpy
 o=next(o for o in s.objects if o.name.startswith('K2 / 0940.') and not o.hide_render)
 title='R1 · 受力折边与腋后余量'
 assert not o.modifiers.get(title)
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(typ,col,name):
  n=g.nodes.new(typ);i=rows.get(col,0);rows[col]=i+1;n.location=(220*col,525-312*i);n.width=180;n.label=name
  return n
 def bind(n,i,a):
  if isinstance(a,bpy.types.NodeSocket):g.links.new(a,n.inputs[i])
  else:n.inputs[i].default_value=a
 geo=node('NodeGroupInput',0,'外衣').outputs[0]
 idx=node('GeometryNodeInputIndex',0,'点号').outputs[0]
 p=node('GeometryNodeInputPosition',0,'局部位置').outputs[0]
 def vec(op,a,b,x):
  n=node('ShaderNodeVectorMath',x,op);n.operation=op
  bind(n,0,a);bind(n,'Scale' if op=='SCALE' else 1,b);return n.outputs[0]
 def read(i):
  t=node('GeometryNodeSampleIndex',1,'布面 '+str(i));t.data_type='FLOAT_VECTOR';t.domain='POINT'
  bind(t,'Geometry',geo);bind(t,'Index',i);bind(t,'Value',p);return t.outputs['Value']
 def load(i,j,axis,start,end,label):
  t=node('ShaderNodeSeparateXYZ',3,label)
  bind(t,0,vec('SUBTRACT',read(i),read(j),2))
  n=node('ShaderNodeMapRange',4,label);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for k,a in enumerate((t.outputs[axis],start,end,0.,1.)):bind(n,k,a)
  return n.outputs[0]
 def mask(i):
  t=node('ShaderNodeMath',5,'里折边 '+str(i));t.operation='COMPARE'
  bind(t,0,idx);bind(t,1,float(i));bind(t,2,.25);return t.outputs[0]
 shear=load(2088,2087,1,-.006,-.036,'左后腋受力')
 rise=load(171,170,2,.008,.0175,'右侧肩端抬升')
 collar=load(171,170,2,.008,.0128,'右侧领下折返受力')
 back=load(54,951,1,-.003,-.020,'右后腋受力')
 pull=load(2088,2087,0,.005,.013,'左肩侧向开度')
 shifts=[]
 for ids,offset,cue in [((1005,1006,1011,1012),(.00072,0.,0.),shear),((2226,),(0.,.00066,-.00056),shear),((169,),(0.,-.0015,.0015),rise),((171,),(0.,-.004,0.),collar),((79,82),(0.,.00155,-.001),back)]:
  v=vec('SCALE',offset,cue,5)
  for i in ids:shifts.append(vec('SCALE',v,mask(i),6))
 for j,d,c in [(2226,(0.,.0023,-.00175),pull),(2236,(0.,-.00051,-.00028),shear)]:
  shifts.append(vec('SCALE',vec('SCALE',d,c,5),mask(j),6))
 x=7
 while len(shifts)>1:
  shifts=[vec('ADD',shifts[i],shifts[i+1],x) if i+1<len(shifts) else shifts[i]for i in range(0,len(shifts),2)];x+=1
 n=node('GeometryNodeSetPosition',x,'保留缝线定位点');bind(n,'Geometry',geo);bind(n,'Offset',shifts[0])
 bind(node('NodeGroupOutput',x+1,'整理后外衣'),0,n.outputs[0])
 o.modifiers.new(title,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=title,left_back_mm=.72,left_under_mm=[0,.66,-.56],right_fold_mm=[0,-1.5,1.5],right_band_mm=[0,-4,0],right_under_mm=[0,1.55,-1],left_pull_mm=[0,2.30,-1.75],left_trim_mm=[0,-.51,-.28])
