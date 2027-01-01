"""V52.3 static, independent armature pose plus editable V523_RelaxFit corrections."""
import sys,bpy,math,numpy as np,itertools
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from math import radians
def name(m):
 n=m.name
 if 'id523' in m:return str(m['id523'])
 if 'Game_' in n:return n[-4:]
 if n.endswith(('_Clay','_Dress')):return '0972' if n.endswith('_Clay')else 'Dress'
 return n.replace('V521_','')
def rotate(o,ang=23,fore=25,sway=0,curl=-12,wrist=19):
 for side,sign in [('L',1),('R',-1)]:
  prev=Matrix.Identity(3)
  for b,y,x in [('UpperArm_1',ang,sway),('Forearm_1',fore,curl),('Wrist',wrist,curl)]:
   bone=o.pose.bones['DEF-'+b+'.'+side]
   Q=bone.bone.matrix_local.to_3x3().normalized()
   t=Matrix.Rotation(radians(x),3,'X')@Matrix.Rotation(radians(sign*y),3,'Y')
   a=Q.transposed()@prev.transposed()@t@Q
   bone.rotation_mode='QUATERNION';bone.rotation_quaternion=a.to_quaternion()
   prev=t
 bpy.context.view_layer.update()
def meshes(scene):
 dg=bpy.context.evaluated_depsgraph_get()
 out={}
 for o in scene.objects:
  if o.type!='MESH':continue
  n=name(o)
  e=o.evaluated_get(dg);m=e.data
  p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
  m.calc_loop_triangles()
  f=np.zeros((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
  wm=np.asarray(e.matrix_world);p=(p@wm[:3,:3].T+wm[:3,3])*1000
  out[n]=(p,f)
 return out
def audit(g,which=None):
 t={n:BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True) for n,(p,f) in g.items()}
 if not which:which='0000 0935 0936 0937 0938 0939 0940 0941 0942 0943 0954 0955 0956 0958 0972 0974 Dress'.split()
 hits={}
 for i,j in itertools.combinations_with_replacement(sorted(g),2):
  if i not in which and j not in which:continue
  pairs=t[i].overlap(t[j])
  if i==j:
   f=g[i][1]
   pairs=[(a,b)for a,b in pairs if a<b and not set(f[a])&set(f[b])]
  if not pairs:continue
  x,y=np.asarray(pairs).T
  a=g[i][0][g[i][1][x]]
  b=g[j][0][g[j][1][y]]
  d=a[:,:,None,:]-b[:,None,:,:]
  keep=np.sum(d*d,axis=3).min((1,2))>4e-6
  if not keep.any():continue
  hits[i+'/'+j]=(x[keep],y[keep])
 return hits

def independent(scene):
 C=bpy.context
 C.window.scene=scene;scene.frame_set(1);C.view_layer.update()
 src=next(o for o in scene.objects if o.type=="ARMATURE")
 tag="R"+scene.name[:4].strip().replace(" ","_")+"_"
 ob=src.copy();ob.name=tag+'Keystone'
 ob.data=src.data.copy();ob.data.name=ob.name
 ob.animation_data_clear()
 replacements={src:ob}
 for x in list(scene.objects):
  if x.type!="MESH":continue
  m=x.copy();m.name=tag+x.name;m['id523']=name(x)
  if m.parent==src:m.parent=ob
  for a in m.modifiers:
   if a.type=='ARMATURE' and a.object==src:a.object=ob
  replacements[x]=m
 for m in replacements.values():
  for a in m.modifiers:
   if a.type!='NODES' or not a.show_render:continue
   if a.name.startswith('44'):
    a.show_render=a.show_viewport=False
    continue
   if not any(pin.type=='OBJECT' and pin.default_value in replacements for nd in a.node_group.nodes for pin in nd.inputs):continue
   a.node_group=a.node_group.copy()
   for nd in a.node_group.nodes:
    for pin in nd.inputs:
     if pin.type=='OBJECT' and pin.default_value in replacements:pin.default_value=replacements[pin.default_value]
 kids=list(scene.collection.children)
 extra=[x for x in scene.objects if x.type not in ('MESH','ARMATURE')]
 for col in kids:scene.collection.children.unlink(col)
 for x in list(scene.collection.objects):
  if x in replacements:scene.collection.objects.unlink(x)
 col=bpy.data.collections.new(tag+'垂臂')
 scene.collection.children.link(col)
 for x in list(replacements.values())+extra:
  if x.name not in scene.collection.objects:col.objects.link(x)
 assert len([x for x in scene.objects if x.type=='ARMATURE'])==1
 C.view_layer.update()
 return ob
def ramp(x,a,b):
 u=np.clip((x-a)/(b-a),0.,1.)
 return u*u*(3.-2.*u)
def rigid(a,b):
 c=a.mean(0);d=b.mean(0)
 u,_,v=np.linalg.svd((a-c).T@(b-d))
 return (a-c)@u@v+d
def desired(g0,g):
 q={}
 for n,(p,f) in g0.items():
  x,y,z=p.T;u=abs(x)
  a=g[n][0].copy()
  if n in ['0972','0938','0939','0940','0943','0937','0974']:
   arm=(u>95)
   if n=='0972': arm&=z>800
   if n in ['0940','0937']:arm&=z>1175
   w=ramp(u,101,208)*(1-.48*ramp(y,35,72)*ramp(z,1130,1220)*ramp(z,1330,1270))
   w*=1.-ramp(z,1270,1320)*ramp(y,22,62)*(1.-ramp(u,156,202))
   if n=='0972':w*=ramp(u,100.,190.)
   if n=='0940':w*=ramp(z,1120,1190)
   if n not in ('0972',):
    v=np.stack((u-100.5,y-21.1,z-1328.6),1)
    W=np.array(Matrix.Rotation(radians(-1),3,'X')@Matrix.Rotation(radians(18),3,'Y'))
    da=(v@W.T-v)
    da[:,0]*=np.sign(x)
    a+=(da-(a-p))*ramp(u,119,160)[:,None]*(ramp(z,1170,1230)*ramp(z,1320,1260))[:,None]
   a=p+(a-p)*w[:,None]
  if n in ['0938','0939','0941','0942','0955','0956']:
   uu,zz=abs(a[:,0]),a[:,2]
   b=224-90*ramp(zz,1010,1160)
   b-=18*ramp(zz,1005,1070)
   a[:,0]+=np.sign(x)*ramp(zz,1180,1100)*.78*np.logaddexp(0,(b-uu)/5.)*5.
   if n in ['0955','0956']:a=rigid(p,a)
  if n in ['0954','0958','0000']:
   w=ramp(u,101,208)*(1.-ramp(y,66,128)*(1.-ramp(u,159,212)))
   a=rigid(p,p+(a-p)*w[:,None])
   if n=='0000':a+=np.array([1.,-2.,2.])
   if n=='0954':a+=np.array([-3.,0.,4.])
  if n=='0958':a+=np.array([-1.8,-1.5,-10.])
  q[n]=a,f
 return q

def corrections(scene,ob,raw,target):
 mats={b.name:np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3()) for b in ob.pose.bones if b.bone.use_deform}
 notes={}
 for x in scene.objects:
  if x.type!='MESH':continue
  n=name(x)
  delta=target[n][0]-raw[n][0]
  dx=np.linalg.norm(delta,axis=1)
  if dx.max()<.002 or n=='0974':continue
  assert x.matrix_world.is_identity or np.abs(np.array(x.matrix_world)-np.eye(4)).max()<1e-5
  assert len(x.data.vertices)==len(dx)
  x.data=x.data.copy()
  if not x.data.shape_keys:x.shape_key_add(name="Basis",from_mix=False)
  m=x.data
  assert m.shape_keys.use_relative
  sh=x.shape_key_add(name="V523_RelaxFit",from_mix=False)
  ref=np.empty((len(dx),3),'f')
  m.shape_keys.reference_key.data.foreach_get("co",ref.ravel())
  gp={g.index:mats[g.name] for g in x.vertex_groups if g.name in mats}
  active=np.where(dx>.00005)[0]
  weights=np.zeros((len(active),3,3))
  total=np.zeros(len(active))
  for i,ix in enumerate(active):
   for u in m.vertices[int(ix)].groups:
    if u.group not in gp or u.weight<=0:continue
    weights[i]+=gp[u.group]*u.weight
    total[i]+=u.weight
  weights[total<=0]=np.eye(3)
  total[total<=0]=1.
  offset=(np.linalg.inv(weights)@(delta[active]*total[:,None])[:,:,None])[:,:,0]
  ref[active]+=offset*.001
  sh.data.foreach_set("co",ref.ravel());sh.value=1.
  m.shape_keys.update_tag();m.update()
  notes[n]=[int(len(active)),float(dx.max())]
 bpy.context.view_layer.update()
 return notes
def apply(scene):
 ob=independent(scene)
 neutral=meshes(scene)
 rotate(ob,18,21,-1,-11,21)
 raw=meshes(scene)
 target=desired(neutral,raw)
 notes=corrections(scene,ob,raw,target)
 return notes

