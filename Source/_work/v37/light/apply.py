"""Head-locked analytic face shading. Blender driver simple expressions only, no load hook."""
import bpy, math
from mathutils import Matrix,Vector
def apply(s,ctrl):
 s0=s.frame_current;s.frame_set(1);vl=bpy.context.view_layer
 R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head']
 lamp=s.objects['主光 · 天光'];studio=s.objects['13 · Studio']
 assert lamp.data.type=='SUN'
 # Unit frame whose world matrix is the identity in v36's A stand.
 h=bpy.data.objects.new('37 · 头部光照基准',None)
 s.collection.objects.link(h);h.empty_display_size=.024;h.empty_display_type='ARROWS'
 h.parent=R;h.parent_type='BONE';h.parent_bone=B.name
 h.matrix_parent_inverse=(R.matrix_world@B.matrix@Matrix.Translation((0,B.bone.length,0))).inverted()
 h.hide_render=False;h.hide_select=True;h.hide_set(True);vl.update()
 def drv(ob,path,vars,expr):
  d=ob.driver_add(path).driver;d.type='SCRIPTED'
  for k,t,data in vars:
   a=d.variables.new();a.name=k;a.type='SINGLE_PROP';a.targets[0].id=t;a.targets[0].data_path=data
  d.expression=expr;assert d.is_simple_expression,expr
 def axis(ob,i,j):return (ob,'matrix_world[%d][%d]'%(i,j))
 def node(g,t,x,y,label=''):
  n=g.nodes.new('ShaderNode'+t if not t.startswith('Node')else t);n.location=(x,y);n.label=label;n.width=194;return n
 def connect(g,a,b):
  if isinstance(a,bpy.types.NodeSocket):g.links.new(a,b)
  else:b.default_value=a
 for i,k in enumerate('XYZ'):
  prop='HeadLight'+k;ctrl[prop]=0.
  ctrl.id_properties_ui(prop).update(min=-1.,max=1.,description='光源在头部局部坐标的方向 · 由主光和 DEF-Head 决定')
  vs=[(a,*axis(h,i,j))for j,a in enumerate('uvw')]+[(a,*axis(lamp,2,j))for j,a in enumerate('xyz')]
  drv(ctrl,'["'+prop+'"]',vs,'(u*x+v*y+w*z)/sqrt(max(1e-12,(u*u+v*v+w*w)*(x*x+y*y+z*z)))')
 ctrl.update_tag();s.frame_set(1)
 q=bpy.data.node_groups.new('37 · 头部光向','ShaderNodeTree')
 for title in ('头部局部光向','头部局部法线','A 站姿位置','世界主光'):q.interface.new_socket(name=title,in_out='OUTPUT',socket_type='NodeSocketVector')
 out=node(q,'NodeGroupOutput',570,250);key=node(q,'CombineXYZ',-185,305,'主光 × 头部逆旋转');n=node(q,'CombineXYZ',225,48,'头部空间法线')
 world=node(q,'CombineXYZ',-85,-685,'主光真实方向')
 tex=node(q,'TexCoord',-80,-315,'固定在 A 姿的归一坐标');tex.object=h
 norm=node(q,'NewGeometry',-905,36,'表面法线')
 for i,k in enumerate('XYZ'):
  drv(key.inputs[i],'default_value',[('l',ctrl,'["HeadLight'+k+'"]')],'l')
  drv(world.inputs[i],'default_value',[('l',*axis(lamp,2,i))],'l')
  t=node(q,'CombineXYZ',-904,-388-i*196,'头部 '+k+' 轴')
  for j in range(3):drv(t.inputs[j],'default_value',[('u',*axis(h,i,j))],'u')
  u=node(q,'VectorMath',-657,-388-i*196,'归一');u.operation='NORMALIZE';q.links.new(t.outputs[0],u.inputs[0])
  d=node(q,'VectorMath',-421,-388-i*196,'点积');d.operation='DOT_PRODUCT';q.links.new(norm.outputs['Normal'],d.inputs[0]);q.links.new(u.outputs[0],d.inputs[1]);q.links.new(d.outputs[1],n.inputs[i])
 for j,o in enumerate((key.outputs[0],n.outputs[0],tex.outputs['Object'],world.outputs[0])):q.links.new(o,out.inputs[j])
 g=bpy.data.node_groups['34 · 颊面光影与鼻侧半影']
 assert g.users==1
 g.name='37 · 颊面与眼窝 · 随头局部光影'
 k=node(g,'Group',-5720,390,'局部位置 · 法线 · 光源');k.node_tree=q
 # The angle between the camera and the surface stays in world space.
 for old,new in [(g.nodes['Geometry'].outputs['Position'],k.outputs[2]),(g.nodes['Group'].outputs[0],k.outputs[0])]:
  for l in list(old.links):g.links.new(new,l.to_socket)
 g.links.new(k.outputs[1],g.nodes['Mix (Legacy)'].inputs[2]);g.nodes.remove(g.nodes['Group'])
 # Continuous left/right transition when the light crosses the nose.
 g.nodes['Math.012'].operation='MULTIPLY';g.nodes['Math.012'].inputs[1].default_value=1.
 sign=node(g,'MapRange',-3930,360,'过中线 · 连续换侧');sign.interpolation_type='SMOOTHSTEP';sign.clamp=True
 for j,val in enumerate((g.nodes['Math.012'].outputs[0],-.14,.14,-1.,1.)):connect(g,val,sign.inputs[j])
 g.links.new(sign.outputs[0],g.nodes['Math.013'].inputs[1])
 g.nodes['Map Range.002'].inputs[1].default_value=-.012
 g.nodes['Map Range.002'].inputs[2].default_value=.012
 # Gentle upper-lid penumbra. V36 A eye centers are approximately ±36mm in x.
 g.nodes['Ambient Occlusion'].inputs['Distance'].default_value=.0066
 g.nodes['Mix (Legacy).005'].inputs[2].default_value=(.944,.908,.927,1.)
 def op(oper,a,b,x,y):
  t=node(g,'Math',x,y);t.operation=oper;connect(g,a,t.inputs[0]);connect(g,b,t.inputs[1]);return t.outputs[0]
 z=g.nodes['Separate XYZ.001'].outputs
 light=g.nodes['Separate XYZ'].outputs
 ax=op('ABSOLUTE',z[0],0,-4060,-2140)
 dx=op('SUBTRACT',ax,.036,-3820,-2140);dx=op('MULTIPLY',dx,1/.035,-3580,-2140)
 dz=op('SUBTRACT',z[2],1.520,-3820,-2410);dz=op('MULTIPLY',dz,1/.014,-3580,-2410)
 rr=op('ADD',op('MULTIPLY',dx,dx,-3330,-2140),op('MULTIPLY',dz,dz,-3330,-2410),-3070,-2140)
 mask=node(g,'MapRange',-2820,-2140,'上睑羽化');mask.interpolation_type='SMOOTHSTEP';mask.clamp=True
 for j,val in enumerate((rr,1.,.05,0.,1.)):connect(g,val,mask.inputs[j])
 sy=node(g,'MapRange',-2820,-2500,'来自前上方');sy.interpolation_type='SMOOTHSTEP';sy.clamp=True
 for j,val in enumerate((z[1],-.01,-.05,0.,1.)):connect(g,val,sy.inputs[j])
 strength=op('MULTIPLY',mask.outputs[0],sy.outputs[0],-2580,-2140)
 sz=op('ADD',.64,op('MULTIPLY',light[2],.30,-2820,-2880),-2580,-2630)
 amt=op('MULTIPLY',strength,sz,-2330,-2140)
 soft=node(g,'MixRGB',-2060,-2160,'眼窝淡紫半影');soft.blend_type='MULTIPLY';soft.inputs[2].default_value=(.963,.930,.978,1.)
 g.links.new(amt,soft.inputs[0]);g.links.new(g.nodes['Mix (Legacy).005'].outputs[0],soft.inputs[1]);g.links.new(soft.outputs[0],g.nodes['Mix (Legacy).006'].inputs[2])
 # Replace V13 fixed world directional tint, preserving subtle bounced contribution.
 mat=bpy.data.materials['34 · 肌肤 · 软分界'];tr=mat.node_tree
 for i,nam in enumerate(['Vector Math.011','Vector Math.051']):
  o=tr.nodes[nam]
  x,y=o.location;group=node(tr,'Group',x-605,y-344,'V37 · 真实主光');group.node_tree=q
  v=node(tr,'VectorMath',x-293,y-311,'脸部主光' if i==0 else '反射补光');v.operation='MULTIPLY'
  tr.links.new(group.outputs[3],v.inputs[0]);v.inputs[1].default_value=(1.075,1.05,.68)if i==0 else (-.34,-1.22,.68)
  tr.links.new(v.outputs[0],o.inputs[1])
 tr.nodes['Group.001'].label=g.name
 for tree in (g,tr,q):tree.update_tag()
 s.frame_set(s0);vl.update()
 return {'head_frame':h.name,'node_group':q.name,'material':mat.name,'properties':['HeadLight'+k for k in 'XYZ'],'light_driver_count':len(q.animation_data.drivers),'A_light':[ctrl['HeadLight'+k]for k in 'XYZ']}

