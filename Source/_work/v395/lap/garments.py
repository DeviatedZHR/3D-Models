"""V38.5 pose-aware interpolation for the four existing PMX garment shells.
For the calibrated body, longitudinal elevation (rad) predicts which of the ten
original V38 drapes should carry the front panel. No timeline swing or cloth
integration. No action is attached to the four Key datablocks (V39 reserved).
"""
import bpy,numpy as np,json
from pathlib import Path

def S(x,a,b):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3.-2.*u)

def adapt(scene,spans):
 r=scene.objects['RIG_FEMEND'];old=scene.frame_current
 def sel(n):return next(o for o in scene.objects if o.name.startswith(n))
 G=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
 scene.frame_set(1);bpy.context.view_layer.update()
 assert '38.5 · 服装屈髋映射' not in scene.objects, 'Apply to an uncorrected copy.'
 ctrl=bpy.data.objects.new('38.5 · 服装屈髋映射',None);scene.collection.objects.link(ctrl)
 ctrl.empty_display_size=.035;ctrl.location=(.32,.085,.905)
 ctrl['blend']=1.;ctrl.id_properties_ui('blend').update(min=0.,max=1.,description='1 动捕屈髋 / 0 传统骨盆高度')
 def var(d,n,p):
  v=d.variables.new();v.type='SINGLE_PROP';v.name=n
  v.targets[0].id,v.targets[0].data_path=(r,p)if isinstance(p,str)else(ctrl,'["'+p[0]+'"]')
 def make(fc,expr,**kwargs):
  d=fc.driver;d.type='SCRIPTED'
  for n,p in kwargs.items():var(d,n,p)
  d.expression=expr
  assert len(expr)<250 and d.is_simple_expression,expr
 def prop(n,expr,**kwargs):
  ctrl[n]=0.;make(ctrl.driver_add('["'+n+'"]'),expr,**kwargs)
 # Hip-axis projection cancels full-body yaw. Work in the armature coordinate basis.
 for axis,j in [('dx',0),('dy',1)]:
  prop(axis,'l-r',l=f'pose.bones["Thigh.L"].head[{j}]',r=f'pose.bones["Thigh.R"].head[{j}]')
 for h in 'LR':
  pre=f'pose.bones["Thigh.{h}"].vector'
  # Use head/tail differences rather than matrix array order in Blender drivers.
  b=f'pose.bones["Thigh.{h}"].'
  prop('e'+h,'atan2(((X-x)*v-(Y-y)*u)/max(.08,sqrt(u*u+v*v)),z-Z)',u=['dx'],v=['dy'],x=b+'head[0]',y=b+'head[1]',z=b+'head[2]',X=b+'tail[0]',Y=b+'tail[1]',Z=b+'tail[2]')
 zloc='pose.bones["TORSO-Spine"].location[1]'
 prop('load','min(1,max(0,(-z-.025)/.083))',z=zloc)
 prop('angle','min(1.556,max(0,.5*(l+r)+.16*abs(l-r)*w))',l=['eL'],r=['eR'],w=['load'])
 prop('predict','((((.05781687*a-.22239826)*a+.33344570)*a+.01797363)*a-.00046057)',a=['angle'])
 # Keep low-amplitude walking close to the calibrated standing fit; a squat/lap
 # depends on both leg elevation and vertical support. Existing poses before the
 # motion-capture range always use the original V38 articulation.
 prop('depth','z-g*w*w*(3-2*w)*(z+d)*.78 if frame>=701 else z',z=zloc,w=['load'],d=['predict'],g=['blend'])
 count=0
 for o in G:
  sk=o.data.shape_keys
  for fc in sk.animation_data.drivers:
   if '38 · 髋屈' not in fc.data_path and '38 · 迈步' not in fc.data_path:continue
   for u in fc.driver.variables:
    if u.name=='z':
     t=u.targets[0];assert t.data_path==zloc,t.data_path
     t.id=ctrl;t.data_path='["depth"]';count+=1
  sk.update_tag();o.data.update()
 assert count==42,count
 # Large strides can lower the root without matching two-sided seat loading.
 # Keep side-specific folds active until bilateral flexion carries the hem.
 for fc in G[0].data.shape_keys.animation_data.drivers:
  if '38 · 迈步' in fc.data_path:
   d=fc.driver
   side='L' if '.L' in fc.data_path else 'R'
   var(d,'q',['e'+side]);var(d,'g',['blend'])
   d.expression='min(1,max(0,(sin(q)-.194)/.211))*min(1,max(0,(.102+z)/.041)) if g>.5 and frame>=701 else '+d.expression
 def patch(o,name,D,expr,**kwargs):
  k=o.shape_key_add(name='38.5 · '+name,from_mix=False);k.slider_min=-1.
  V=np.empty((len(o.data.vertices),3),'f');o.data.shape_keys.key_blocks[0].data.foreach_get('co',V.ravel())
  k.data.foreach_set('co',np.ascontiguousarray(V+.001*D@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T,'f').ravel())
  make(k.driver_add('value'),'g*('+expr+') if frame>=701 else 0',g=['blend'],**kwargs)
  o.data.update();o.data.shape_keys.update_tag()
 def zero(o):
  obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(obj.data.vertices),3),'f');obj.data.vertices.foreach_get('co',X.ravel());M=np.array(obj.matrix_world)
  return 1000*(X@M[:3,:3].T+M[:3,3])
 for o in G:
  x,y,z=zero(o).T
  for side,h in [('L',1),('R',-1)]:
   upper=S(z,995,939)*S(z,846,909)*S(y,5,44)*S(x*h,8,95)
   knee=S(z,876,799)*S(y,-40,-99)*np.exp(-((x-h*76)/78.)**2)
   D=np.c_[upper*3.2*h,upper*3.2-12.*knee,2.8*knee]
   patch(o,'迈步 · 裙裾让位.'+side,D,'min(1,max(0,(q-.26)/.43))*min(1,max(0,(.151+z)/.061))',q=['e'+side],z=['depth'])
  rear=S(z,984,948)*S(z,870,915)*S(y,32,70)*S(abs(x),40,78)
  patch(o,'俯身 · 后髋余量',np.c_[rear*np.sign(x)*1.3,rear*3.6,0.*x],'min(1,max(0,(q-.009)/.035))',q='pose.bones["TORSO-Spine"].rotation_quaternion[1]')
  under=S(y,12,94)*S(z,896,823)
  patch(o,'落座 · 后摆过渡',np.c_[0.*x,under*1.2,under*9.0],'min(1,max(0,(-z-.289)/.036))',z=['depth'])
 # Measured soft seat width 337mm, depth 273mm. Seat top compresses under the
 # last 24mm of descent. Preserve its base, rigid plinth and chair position.
 seat=sel('38 · 座垫')
 if not seat.data.shape_keys:seat.shape_key_add(name='Basis',from_mix=False)
 local=np.asarray([v.co[:]for v in seat.data.vertices]);w=S(local[:,2],-.02,.018)
 patch(seat,'落座 · 软垫压缩',np.c_[w*0,w*0,-w*23.0],'min(1,max(0,(.52525-.5*(u+v))/.023))',u='pose.bones["Thigh.L"].head[2]',v='pose.bones["Thigh.R"].head[2]')
 # Local rear contact under the brooch. The brooch stays rigid, silk alone
 # rolls into the relief in the mount as the chest turns toward the left.
 ribbon=sel('31 · 蓝缎飘带')
 z=zero(ribbon)[:,2];w=S(z,1225,1255)
 ctrl['mount']=1.;ctrl.id_properties_ui('mount').update(min=0.,max=1.,description='蓝缎近胸针固定端让位')
 patch(ribbon,'蓝缎 · 胸针背面余量',np.c_[w*0,-2.85*w,w*0],'h*min(1,max(0,(u-.021)/.021))*min(1,max(0,(u-.021)/.021))*(3-2*min(1,max(0,(u-.021)/.021)))',h=['mount'],u='pose.bones["FK-Spine"].rotation_quaternion[2]')
 ctrl['说明']='采样原 V38 的 10 个双脚落座锚点，按双腿相对骨盆横轴的仰角连续插值。blend=0 回到旧映射。V39 在这个基础上单独计算衣摆摆动。'
 ctrl['spans']=json.dumps(spans,ensure_ascii=False)
 ctrl.update_tag();scene.frame_set(old);bpy.context.view_layer.update()
 return dict(controller=ctrl.name,drives=count,range=[701,1160])
