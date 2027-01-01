from pathlib import Path
import numpy as np
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-16)
def ease(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def fit(v):
 x,y,z=v.T;ring=(x<0)&(x>-182)&(z>610)&(z<875)
 u=np.c_[x+85,(y+4)*.92];th=np.arctan2(u[:,1],u[:,0]);d=np.linalg.norm(u,axis=1)
 # Two short zones of the previous edge flow, restricted to the viewer-left thigh.
 mix=ease((z-700)/34)*ease((827-z)/21)*ease((20-y)/42)*ease((-32-x)/23)
 patches=1-(1-ease((-x-107)/23))*(1-ease((104+x)/17))
 mix*=patches
 sel=np.flatnonzero(ring&(mix>0.));idx=np.flatnonzero(ring)
 out=np.zeros_like(v);normal=np.zeros_like(v)
 for k in sel:
  a=((th[idx]-th[k]+np.pi)%(np.pi*2)-np.pi)*67;h=z[idx]-z[k]
  w=np.exp(-.5*((a/21.)**2+(h/28.)**2));w*=1/(1+np.sum(w))
  X=np.stack([np.ones(len(idx)),a,h,a*a,a*h,h*h,a**3,a*a*h,a*h*h,h**3],1)
  W=w[:,None]*X;res=np.linalg.solve(W.T@X,W.T@d[idx])
  g,da,dh=res[:3];mat=np.array([1.,.92]);rad=u[k]/d[k]
  # Preserve the two z sections and original bone weights. Sub-mm radial correction only.
  out[k,:2]=np.clip(g-d[k],-.25,.25)*rad/mat*mix[k]
  perp=np.array([-rad[1],rad[0]])
  normal[k,:2]=(rad-perp*da*67/g)*mat;normal[k,2]=-dh
 return out,sel,unit(normal),mix
def apply(s,o):
 import bpy
 from mathutils import Vector
 ob=o['0972']
 if ob.get('KS541Thigh'):return
 if ob.data.users>1:ob.data=ob.data.copy()
 m=ob.data;n=len(m.vertices)
 assert n==12003 and not m.has_custom_normals
 p=np.array([v.co[:]for v in m.vertices])*1000
 shift,idx,nrm,w=fit(p)
 assert np.max(np.linalg.norm(shift,axis=1))<.3
 for i in idx:
  dv=shift[i]*.001
  if m.shape_keys:
   for key in m.shape_keys.key_blocks:key.data[int(i)].co+=Vector(dv)
  m.vertices[int(i)].co=(p[i]+shift[i])*.001
 m.update()
 normal=np.array([v.normal[:]for v in m.vertices])
 active=np.zeros_like(normal)
 active[idx]=unit((normal*(1-w[:,None])+w[:,None]*nrm)[idx])
 # Keep rest normals native. Apply a local transported correction to the final, posed corner normals.
 rest=np.zeros_like(normal);rest[idx]=normal[idx]
 delta=np.zeros_like(normal);delta[idx]=active[idx]-rest[idx]
 transport=delta-2*np.sum(delta*rest,axis=1)[:,None]*rest
 for lab,arr in [('KS541_thigh_rest',rest),('KS541_thigh_transport',transport)]:
  m.attributes.new(lab,'FLOAT_VECTOR','POINT').data.foreach_set('vector',arr.astype('f').ravel())
 m.update()
 g=bpy.data.node_groups.new('V54.1 · 大腿局部法线','GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 def node(t,x,y):n=g.nodes.new(t);n.location=(x*195,y*190);return n
 def link(a,b):g.links.new(a,b)
 def attr(name,y):
  q=node('GeometryNodeInputNamedAttribute',-4,y);q.data_type='FLOAT_VECTOR';q.inputs[0].default_value=name;return q.outputs[0]
 def op(mode,a,b,x,y):
  q=node('ShaderNodeVectorMath',x,y);q.operation=mode;link(a,q.inputs[0])
  if b is not None:link(b,q.inputs[1])
  return q.outputs[0]
 live=node('GeometryNodeInputNormal',-4,2).outputs[0]
 rest=attr('KS541_thigh_rest',0);d=attr('KS541_thigh_transport',-2)
 axis=op('NORMALIZE',op('ADD',rest,live,-3,0),None,-2,0)
 cor=op('REFLECT',d,axis,-1,-1)
 out=op('ADD',live,cor,0,1)
 q=node('GeometryNodeSetMeshNormal',1,2);q.mode='FREE';q.domain='CORNER'
 link(node('NodeGroupInput',-1,3).outputs[0],q.inputs[0]);link(out,q.inputs[1])
 link(q.outputs[0],node('NodeGroupOutput',2,2).inputs[0])
 ob.modifiers.new('V54.1 · 大腿局部法线','NODES').node_group=g
 ob['KS541Thigh']=int(len(idx));ob.update_tag();bpy.context.view_layer.update()
