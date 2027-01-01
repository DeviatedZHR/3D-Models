"""V62-X2's zero-inertia pose corrections only. Dependencies: X2 opened via base.py,
V62 mesh.py, actions.py and tool() reading V62 modules. No XPBD, spring, velocity,
contact or frame-specific input. Call install_pose63(start,count) on clear secondary tracks."""
exec(tool('flex61'))
exec(tool('adapt61').split('def install_adapt61(')[0].replace("exec(tool('adapt_xpbd'))",""))
def install_pose63(start,count):
 d=adapt_sample61(start,count)
 n=count;groups=bpy.data.node_groups;leg=d['legs'];chest=d['chest']
 def node(g,label):return next(x for x in g.nodes if x.label==label)
 def xyz(g,label,v):
  return {node(g,label).inputs[k].path_from_id('default_value'):v[:,k,None]for k in range(3)}
 def ease(v):
  u=np.clip(v,0.,1.);return u*u*(3.-2.*u)
 names=[]
 def add(owner,label,curves):
  names.append(strip_action(owner,'Y1 · 本体姿态 / '+label,curves,start).name)
 # W1 bilateral leg drape, plus shoulder and waist clearance. Omit rate-based cornering.
 hem=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 split=np.abs(leg[:,0,0]-leg[:,1,0]);slope=np.abs(np.arctan2(chest[:,2,0],chest[:,2,2]))
 twist=np.abs(np.arctan2(chest[:,1,0],chest[:,0,0]))
 forward=np.maximum(0.,-chest[:,1,2]);crouch=np.minimum(-leg[:,0,1],-leg[:,1,1])
 load=np.maximum.reduce([ease((slope-.072)/.025),ease((split-.15)/.135),
  2.15*ease((twist-.098)/.012),2.1*ease((forward-.113)/.018),
  2.1*ease((split-.12)/.106),1.88*ease((crouch-.015)/.062)])
 curves={node(hem,'侧向负荷').inputs[0].path_from_id('default_value'):load[:,None]}
 zero=np.zeros((n,3))
 for zone in ('左前','右前','左后','右后'):curves.update(xyz(hem,'惯性 · '+zone,zero))
 add(hem,'腰部',curves)
 bones=flex61(d)
 for b in ks.pose.bones:
  if b.name.startswith('V36-Wing-') or (b.name.startswith('Hair_') and b.name.endswith(('_2','_3'))):
   bones[b.path_from_id('rotation_quaternion')]=np.tile([1.,0,0,0],(n,1))
 add(ks,'双腿衣料',bones)
 for k,key in enumerate(['U.L','D.L','U.R','D.R']):
  g=groups['V60 · 腰羽渐弯 '+key]
  add(g,key,dict(xyz(g,'羽根位置',d['pivot'][:,k]),**xyz(g,'分层余振',zero)))
 # Ribbon-specific static allowance follows the same fixed expression as V62.
 stats={}
 for key,lift,stand in [('0948',.009,.0011),('0949',.009,.0115),('0950',.007,.0011)]:
  g=groups['V60 · 丝带惯性 '+key]
  arc=node(g,'固定上部');L=arc.inputs[1].default_value-arc.inputs[2].default_value
  gap=stand+lift*(.5+.5*np.tanh(-.85/1.65))
  sy=np.full(n,-gap);dz=sy*sy/(2*L)
  if key=='0950':
   lean=np.clip(d['C'][:,2,1],0.,.72)
   free=ease((lean-.21)/.31)
   sy+=free*(np.minimum(sy,-.975*L*lean)-sy)
   dz+=free*(L-np.sqrt(np.maximum(0.,L*L-sy*sy))-dz)
  near=np.stack([np.zeros(n),sy,dz],axis=1)
  if key=='0950':
   pitch=np.arctan2(-leg[:,:,1],-leg[:,:,2]).min(axis=1)
   clear=ease((pitch-.70)/.46)
   sy+=clear*(np.minimum(sy,-.90*L)-sy)
   dz+=clear*(L-np.sqrt(np.maximum(0.,L*L-sy*sy))-dz)
  far=np.stack([np.zeros(n),sy,dz],axis=1)
  add(g,key,dict(xyz(g,'中段',near),**xyz(g,'末梢',far)))
  stats[key]=dict(length_mm=L*1000,static_mm=gap*1000,max_near_mm=-near[:,1].min()*1000,max_far_mm=-far[:,1].min()*1000)
 belt=groups['V60 · 后腰 / 饰带随形']
 add(belt,'后腰饰带',{node(belt,'启用绑定').outputs[0].path_from_id('default_value'):np.ones((n,1))})
 update()
 return dict(actions=names,ribbons=stats,peak_waist=float(load.max()),dynamic=False)
