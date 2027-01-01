"""V37 linked gaze & lids, non-destructive to all neutral geometry."""
import bpy,numpy as np
from mathutils import Vector
def adddriver(k,ctrl,expr,vars):
 fc=k.driver_add('value')
 dr=fc.driver;dr.type='SCRIPTED'
 for n,prop in vars.items():
  a=dr.variables.new();a.name=n;a.type='SINGLE_PROP'
  t=a.targets[0];t.id_type='OBJECT';t.id=ctrl;t.data_path='["'+prop+'"]'
 dr.expression=expr;assert dr.is_simple_expression,expr
def apply(s,ctrl):
 if 'lidRest' not in ctrl:ctrl['lidRest']=.09
 ctrl.id_properties_ui('lidRest').update(min=0.,max=.20,soft_min=0.,soft_max=.20,description='放松睁眼时的自然轻合量。归零并将其余面部控制复位即可核验 V29 上睑。')
 face=next(o for o in s.objects if o.name.startswith('S_actor_endminf_face'))
 sk=face.data.shape_keys;K=sk.key_blocks
 ids=np.unique([i for pl in face.data.polygons if pl.material_index==1 for i in pl.vertices])
 assert len(ids)==258
 # Use the evaluated base cage at A. Drive a shallow ocular rotation in head-local space.
 sub=face.modifiers[-1];assert sub.type=='SUBSURF'
 vis=sub.show_viewport;sub.show_viewport=False
 bpy.context.view_layer.update()
 e=face.evaluated_get(bpy.context.evaluated_depsgraph_get())
 W=np.array(e.matrix_world)[:3,:3];P=np.array([e.matrix_world@e.data.vertices[i].co for i in ids])*1000.
 sub.show_viewport=vis
 U=np.empty((len(K[0].data),3),'f');K[0].data.foreach_get('co',U.ravel())
 x,y,z=P.T;h=np.sign(x)
 v={'gx':'gazeX','gy':'gazeY','b':'blink','s':'smile','j':'joy','f':'focus','p':'puzzled','u':'surprise','r':'lidRest'}
 ctrl.update_tag()
 # Per-side tilt of the original stylized iris. Both eyes share a single gaze vector.
 def add(name,delta,expr):
  Q=U.copy();Q[ids]+=(.001*np.asarray(delta)@np.linalg.inv(W).T)
  k=face.shape_key_add(name='37 · '+name,from_mix=False)
  k.data.foreach_set('co',np.ascontiguousarray(Q,'f').ravel())
  k.slider_min=-1;k.slider_max=1
  adddriver(k,ctrl,expr,v)
 a=3.65;d=2.25
 add('共同视线 X',np.c_[np.full_like(x,a),a*h*(.256-.03373*(abs(x)-39)+.00074*(z-1507)),np.zeros_like(x)],'gx*((1-.31*gy*gy)*(1-4*j*b*(1-j*b)))')
 add('共同视线 Z',np.c_[np.zeros_like(x),d*(-.106-.0229*(z-1507)+.00074*(abs(x)-39)),np.full_like(x,d)],'gy*((1-.31*gx*gx)*(1-4*j*b*(1-j*b)))')
 add('共同视线 深度',np.c_[np.zeros_like(x),-np.ones_like(x),np.zeros_like(x)],'0.64*j*b*(1-j)*b*b+.218*gx*gx*((1-.31*gy*gy)*(1-4*j*b*(1-j*b)))*((1-.31*gy*gy)*(1-4*j*b*(1-j*b)))+.058*gy*gy*((1-.31*gx*gx)*(1-4*j*b*(1-j*b)))*((1-.31*gx*gx)*(1-4*j*b*(1-j*b)))')
 # Existing V29 cage and V36 natural/smile paths. Reopening and eye smiles blend without excess closure.
 t='min(1,max(0,r+.040*s+.146*j+.102*f+.018*p-.19*u-.064*gy+.034*max(0,-gy)))'
 adddriver(K['26 · 自然眨眼'],ctrl,'(1-b)*'+t+'+b*(1-j)',v)
 adddriver(K['13 · 眨眼'],ctrl,'b*j',v)
 adddriver(K['13 · 抬上睑'],ctrl,'max(0,u*0.27+0.045*gy)* (1-b)',v)
 sk.update_tag();bpy.context.view_layer.update()
 return {'iris_vertex_count':len(ids),'delta_mm':[a,d],'rest':ctrl['lidRest'],'keys':[K[-3].name,K[-2].name,K[-1].name]}

