def seated(d,rig,A,idle,local,delta):
 out=[];Q=Quaternion;Y=Vector((0,1,0))
 for i,weight in enumerate(d['drop']):
  dt=idle.copy()
  pel=Matrix(d['pel'][i]).to_quaternion()
  chest=Matrix(d['torso'][i]).to_quaternion()
  head=Matrix(d['head'][i]).to_quaternion()
  for n in ('上半身','下半身'):dt[n]=local(n,pel)
  for n in ('上半身1','上半身2'):dt[n]=local(n,Q().slerp(pel.inverted()@chest,.5))
  for n in ('首','頭'):dt[n]=local(n,Q().slerp(chest.inverted()@head,.5))
  for side,code,sg in [('左','L',1.),('右','R',-1.)]:
   a,b,c,_=map(Vector,rig['leg'+code])
   u=(b-a).rotation_difference(Vector(d['thigh'+code][i]))@delta(side+'足')
   l=(c-b).rotation_difference(Vector(d['shin'+code][i]))@delta(side+'ひざ')
   foot=delta(side+'足首')
   for n,v in [('足',pel.inverted()@u),('ひざ',u.inverted()@l),('足首',l.inverted()@foot),('つま先',foot.inverted()@delta(side+'つま先'))]:
    dt[side+n]=local(side+n,v)
   active=smooth(weight/.14);fold=float(d['seat_weight'][i]);bend=chest.to_euler().x
   arm=Q(Y,-sg*(.067+.024*smooth(bend/.45)-.052*fold+.078*fold*smooth((-bend-.012)/.07)))@Q(x,-d['swing'+code][i]-bend)
   fore=Q(z,-sg*(.195*active+.62*fold))@Q(x,-d['flex'+code][i]+.23*fold)
   hand=Q(Y,sg*(.06*active-.67*fold))@Q(x,.24*d['flex'+code][i])
   for n,m in [('腕',arm),('ひじ',fore),('手首',hand)]:dt[side+n]=local(side+n,m)@idle[side+n]
   # Turn the palms toward the lap as the elbows come in. Twist about the
   # hand's own central ray to keep the wrist and fingertip trajectory continuous.
   handbone=side+'手首';basis=A[handbone].bone.matrix_local.to_quaternion()
   ray=basis.inverted()@(A[side+'中指１'].bone.head_local-A[handbone].bone.head_local)
   dt[handbone]=dt[handbone]@Q(ray,sg*(.31*active+.69*fold))
   for n in idle:
    if n.startswith(side)and n[-1] in '１２３':
     f=A[side+'中指１'].bone.head_local-A[side+'手首'].bone.head_local
     palm=(A[side+'人指１'].bone.head_local-A[side+'小指１'].bone.head_local).cross(f).normalized()*(-sg)
     dt[n]=local(n,Q(f.cross(palm),.215-.045*fold))@idle[n]
  out.append(dt)
 return out
def chair_cloth(data):
 sl=ks.animation_data.nla_tracks[0].strips[0]
 tier=sl.action.layers[0].strips[0].channelbag(sl.action_slot).fcurves
 pitch=np.mean(np.arctan2(-data['legs'][:,:,1],-data['legs'][:,:,2]),axis=1)
 phase=np.interp(pitch,[0,.415,.593,.827,1.194,1.384],[130,140,145,150,155,160])
 phase[pitch<.012]=171
 cloth={}
 for fc in tier:
  k=fc.data_path
  if 'Drape_' in k or 'clothes_' in k:
   if k not in cloth:cloth[k]=np.zeros((len(pitch),4 if 'rotation' in k else 3))
   cloth[k][:,fc.array_index]=[fc.evaluate(t)for t in phase]
 return cloth
def posture_switch(s,order,clips):
 # Prop visibility is defined by the stage arrangement. Garment weight comes from measured hip height.
 seats=[(a['start'],a['end'])for a,d in zip(order,clips)if 'sit' in d]
 if seats:
  root=bpy.data.objects['P1 · 坐垫中心']
  for i in range(3):
   fc=root.driver_add('delta_scale',i)
   fc.driver.expression='1 if frame<870 or '+' or '.join(str(a)+'<=frame<='+str(b) for a,b in seats)+' else 0'
 g=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 def node(t,x,y,name):
  n=g.nodes.new(t);n.location=(x,y);n.label=name;return n
 def ln(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 src=next(n for n in g.nodes if n.label=='体表坐标')
 p=node('GeometryNodeInputPosition',4100,2200,'实际高度')
 sm=node('GeometryNodeSampleIndex',4300,2200,'骨盆高度');sm.data_type='FLOAT_VECTOR';sm.domain='POINT'
 ln(sm,'Geometry',src.outputs['Geometry']);ln(sm,'Value',p.outputs[0]);ln(sm,'Index',6080)
 z=node('ShaderNodeSeparateXYZ',4500,2200,'重心');ln(z,0,sm.outputs[0])
 gate=node('ShaderNodeMapRange',4700,2200,'站立至屈髋过渡');gate.clamp=True;gate.interpolation_type='SMOOTHSTEP'
 for j,v in enumerate([z.outputs[2],.869,.958,0.,1.]):ln(gate,j,v)
 for i,name in enumerate(['保持原折边','R1 · 衣层联动']):
  old=next(n for n in g.nodes if n.label==name)
  off=old.inputs['Offset'].links[0].from_socket
  n=node('ShaderNodeVectorMath',4900,2200-300*i,'步行与坐姿分配');n.operation='SCALE';ln(n,0,off);ln(n,'Scale',gate.outputs[0]);ln(old,'Offset',n.outputs[0])
 # On a low seat the upper side of the knee bears on the leading fold. Preserve
 # the split between facing and trim by lifting the whole calibrated stack.
 uv=next(n for n in g.nodes if n.label=='绑定空间')
 rest=node('ShaderNodeSeparateXYZ',4600,3000,'前摆参考');ln(rest,0,uv.outputs['Attribute'])
 def fade(val,a,b,j):
  n=node('ShaderNodeMapRange',4870,3300-j*320,'提摆过渡');n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for k,v in enumerate((val,a,b,0.,1.)):ln(n,k,v)
  return n.outputs[0]
 def mul(a,b,j):
  n=node('ShaderNodeMath',5100+210*j,3030,'前摆');n.operation='MULTIPLY';ln(n,0,a);ln(n,1,b);return n.outputs[0]
 q=mul(fade(rest.outputs[1],-.048,-.104,0),fade(rest.outputs[2],.924,.826,1),0)
 soft=mul(q,fade(z.outputs[2],.81,.716,2),1)
 v=node('ShaderNodeVectorMath',5550,2450,'膝盖顶起前摆');v.operation='SCALE';ln(v,0,(0.,-.0024,.0072));ln(v,'Scale',soft)
 out=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
 last=out.inputs[0].links[0].from_socket
 apply=node('GeometryNodeSetPosition',5830,790,'屈髋净空');ln(apply,'Geometry',last);ln(apply,'Offset',v.outputs[0])
 out.location=(6120,500);ln(out,0,apply.outputs[0])
