"""Local ribbon turnover. Positive lower thoracic flexion lifts only the trailing tip."""
import bpy,numpy as np
def apply(s):
 o=s.objects['31 · 蓝缎飘带'];r=s.objects['RIG_FEMEND']
 assert not o.data.shape_keys and o.data.users==1 and s.frame_current==1
 m=np.array(o.matrix_world)
 P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',P.ravel())
 x,y,z=(1000*(P@m[:3,:3].T+m[:3,3])).T
 blend=np.clip((1152-z)/97.,0,1);blend=blend**2*(3.-2.*blend)
 delta=np.array([0.,-.0055,.0006])
 key=o.shape_key_add(name='Basis',from_mix=False)
 k=o.shape_key_add(name='38 · 俯身 · 蓝缎末梢',from_mix=False)
 Q=P+blend[:,None]*(np.linalg.inv(m[:3,:3])@delta)
 k.data.foreach_set('co',Q.astype('f').ravel())
 dr=k.driver_add('value').driver;dr.type='SCRIPTED'
 a=dr.variables.new();a.name='pitch';a.type='TRANSFORMS'
 t=a.targets[0];t.id=r;t.bone_target='FK-RibCage';t.transform_type='ROT_X';t.transform_space='LOCAL_SPACE';t.rotation_mode='XYZ'
 q='min(1,max(0,(pitch-.057)/.098))'
 dr.expression=q+'*'+q+'*(3-2*'+q+')'
 assert dr.is_simple_expression
 bpy.context.view_layer.update()
 return dict(name=k.name,driver=dr.expression,affected=int(np.count_nonzero(blend>0)),max_mm=float(np.linalg.norm(delta)*1000))

