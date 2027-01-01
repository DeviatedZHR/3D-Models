"""V52.6 accessory space (x, forward, height), mm. Keep H0 topology and PMX UVs."""
from rig import *
import bmesh
from mathutils.bvhtree import BVHTree
SCALE={'K1':.90,'K2':.86,'K3':.82}
def xyz(o):return np.array([v.co[:] for v in o.data.vertices])*[1000,-1000,1000]
def smooth(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def apply(o,delta,shape=None):
 me=o.data;move=(delta*[.001,-.001,.001]).astype('f')
 if shape:
  if not me.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  sh=o.shape_key_add(name=shape,from_mix=False)
  points=np.empty_like(move)
  me.shape_keys.reference_key.data.foreach_get('co',points.ravel());sh.data.foreach_set('co',(points+move).ravel());sh.value=1.
  me.shape_keys.update_tag()
 else:
  if me.shape_keys:
   for k in me.shape_keys.key_blocks:
    a=np.empty_like(move);k.data.foreach_get('co',a.ravel());k.data.foreach_set('co',(a+move).ravel())
   me.shape_keys.update_tag()
  else:
   a=np.empty_like(move);me.vertices.foreach_get('co',a.ravel());me.vertices.foreach_set('co',(a+move).ravel())
 me.update()
def metal(ob,s,p,pose):
 # The socket sits slightly below the original axis. Relief is scaled with the wings.
 q=xyz(ob);x,d,z=q.T;h=z-1317
 a=x*s;b=134+(d-134)*s+2.1;t=1314+h*s
 if p:
  # continuous roll towards neckline, with room at both shoulders
  b-=smooth((t-1323)/34)*(11.7 if p==1 else 12.8)*np.exp(-(a/28)**4)
  b-=smooth((1313-t)/29)*2.15
  b-=smooth((t-1313)/12)*smooth((1348-t)/12)*np.exp(-((a-34)/17)**2)*1.4
  b-=smooth((t-1327)/20)*np.exp(-((np.abs(a)-25)/16)**2)*1.2
 if pose=='U':
  b+=6.1*smooth((np.abs(a)-43)/22)*smooth((t-1308)/12)
 apply(ob,np.c_[a,b,t]-q)
def silk(o,s,p):
 q=xyz(o);x,d,z=q.T;n=get(o)
 if n=='0950':
  # Blue tail passes behind the bottom of the brooch, between the two cloth layers.
  a=x.copy();b=d.copy();t=z.copy()
  f=smooth((z-1255)/38)
  a-=f*x*.13
  b-=(.1 if p>=2 else 1.65)*f
 else:
  # Retain the original drop, folds and edge profiles. Limit root adjustments to upper fabric.
  f=smooth((z-1278)/33)
  a=x*(1-f*(1-s));t=z-3*f
  b=d+f*((s-1)*(d-134)+6.4)
  if n=='0949':
   a*=1-.29*smooth((z-1298)/15)
   a-=.18*smooth((z-1295)/14)*smooth((9+x)/5)
   b+=2.7*smooth((z-1292)/19)*smooth((-x-6)/9)
  if n=='0948':a+=1.72*smooth((z-1296)/12)*smooth((5-x)/6)
  b+=1.6*np.exp(-((z-1290)/23)**2)
 apply(o,np.c_[a,b,t]-q)
def shape(o,p):
 n=get(o)
 q=xyz(o);x,d,z=q.T;u=np.abs(x);front=smooth((d-12)/22)
 delta=np.zeros_like(q)
 if p>=2:
  # Preserve the central sternum, waist, neckline, side seams and lower bust.
  g=np.exp(-((u-33)/36)**2-((z-1307)/42)**2)*smooth((1380-z)/27)*smooth((z-1242)/30)*smooth((99-u)/34)*front
  g*=smooth((u-12)/30)*(.15+.85*smooth((1318-z)/32))
  k={'0972':3.95,'Dress':3.95,'0940':3.96,'0937':4.02}.get(n,0)
  delta[:,1]=g*k
  delta[:,2]=g*.75
  if n in ('0972','Dress','0940','0937'):
   delta[:,1]+=.35*smooth((z-1310)/23)*np.exp(-(u/26)**2-((z-1331)/26)**2)*front*smooth((1376-z)/20)
 if p==3 and n in ['0937','0940','Dress']:
  # Directional cloth tension radiates from the two fastening pads.
  dx=u-32;dz=z-(1323+np.sign(x)*3);area=smooth((115-u)/30)*smooth((z-1253)/27)*smooth((1379-z)/20)*front
  pad=np.exp(-(dx/12)**2-(dz/8.2)**2)
  fan=(np.exp(-((dz-.35*dx+1)/3.7)**2)-.65*np.exp(-((dz-.35*dx-6)/3.8)**2))*np.exp(-((dx-23)/30)**2)*smooth(dx/14)
  if n=='0937':
   delta[:,1]+=area*smooth((u-22)/13)*(1.6*fan-.42*pad+.98*np.exp(-(dx/20)**2-((dz+8)/9)**2))
   delta[:,0]-=np.sign(x)*area*np.exp(-(dx/30)**2-(dz/18)**2)*1.6
   delta[:,2]-=area*pad*.98
  elif n=='0940':
   delta[:,1]+=area*smooth((u-29)/27)*.85*np.exp(-((dz+27)/23)**2-((dx-22)/26)**2)*np.sin((dz+.48*dx)/4.4)
  else:delta[:,1]+=area*smooth((u-27)/20)*.24*np.sin(x*.39+dz*.08)*np.exp(-(dx/22)**2-(dz/25)**2)
 # Preserve the hidden return edge of the folded G2 collar at its original seam.
 if n=='0937':
  keep=smooth((d+.68*(z-1320)-105)/8)
  delta*=keep[:,None]
 apply(o,delta,'V526_P%d'%p)
 if p==3 and n in ['0937','0940','Dress']:
  # Keep the G2 satin network underneath a small additional AO pass.
  ox=np.exp(-(dx/23)**2-(dz/17)**2)
  intensity=front*area*np.clip(.65*ox+.40*np.exp(-(u/53)**4-((z-1315)/45)**4),0,1)
  m=o.data.materials[0].copy();o.data.materials[0]=m;m.name='V52.6 · P3 / '+m.name
  a=o.data.attributes.new('V526_Pressure','FLOAT','POINT')
  a.data.foreach_set('value',np.asarray(intensity,'f'))
  nt=m.node_tree;emit=next(node for node in nt.nodes if node.type=='EMISSION')
  prev=emit.inputs['Color'].links[0].from_socket
  def node(t,u,v,title):
   a=nt.nodes.new('ShaderNode'+t);a.location=emit.location+Vector((u,v));a.label=title;return a
  att=node('Attribute',-820,620,'固定区范围');att.attribute_name='V526_Pressure'
  ao=node('AmbientOcclusion',-580,420,'扣背与压褶');ao.samples=8;ao.inputs['Distance'].default_value=.016
  scale=node('Math',-580,650,'局部阴影量');scale.operation='MULTIPLY'
  scale.inputs[1].default_value=.64 if n=='0937'else .44
  mix=node('MixRGB',-260,420,'保留原缎面和色相');mix.blend_type='MULTIPLY'
  for out,inp in [(att.outputs['Fac'],scale.inputs[0]),(scale.outputs[0],mix.inputs[0]),(prev,mix.inputs[1]),(ao.outputs['Color'],mix.inputs[2]),(mix.outputs[0],emit.inputs['Color'])]:nt.links.new(out,inp)
def mesh(sc,n):
 C.window.scene=sc;C.view_layer.update();o=piece(sc,n).evaluated_get(C.evaluated_depsgraph_get());m=o.data
 m.calc_loop_triangles()
 return np.array([(o.matrix_world@v.co)[:]for v in m.vertices])*[1000,-1000,1000],np.array([t.vertices[:]for t in m.loop_triangles])
def surface(sc,n):
 p,f=mesh(sc,n)
 t=BVHTree.FromPolygons(p,f,all_triangles=True)
 def dep(x,z,back=False):
  q=t.ray_cast((x,0 if back else 350,z),(0,1 if back else -1,0),350)[0]
  return float(q.y) if q else -999.
 return dep
def make_seat(sc,arm,k,p):
 lap=surface(sc,'0937');back=surface(sc,'Metal')
 vs=[];fs=[];slots=[];ids=[];stats={}
 def point(x,d,z):
  vs.append((x*.001,-d*.001,z*.001));return len(vs)-1
 def face(f,j,tag):
  fs.append(f);slots.append(j);ids.append(tag)
 def join(r,t,j,tag):
  for i in range(len(t)):face([r[i-1],r[i],t[i],t[i-1]],j,tag)
 # Conformal end plates and slightly tapered studs. All dimensions sampled after modifiers.
 for sg in [-1,1]:
  x=sg*32;z=1323+sg*3
  c=lap(x,z);b=back(x,z,True)
  assert c>0 and b>0,(k,x,c,b)
  stats[str(sg)]=[c,b,b-c]
  # Fit a tangent patch against the local triangle surface, including the seam ridge.
  slope=np.array([-.10 if sg<0 else .03,-.56 if sg<0 else -.78])
  ct=max(lap(x+u,z+w)-slope[0]*u-slope[1]*w for u in np.linspace(-3.8,3.8,23)for w in np.linspace(-3.32,3.32,23)if u*u+(w/.87)**2<3.84**2)
  stats[str(sg)].extend([ct,ct-c])
  def pad(r,shift,depth):
   row=[]
   for i in range(40):
    a=math.tau*i/40;u=x+math.cos(a)*r*.814;w=z+math.sin(a)*r*.71
    dep=lap(u,w);h=back(u,w,True)
    if dep<0 or abs(dep-c)>10:dep=c-.55*(w-z)
    if h<0 or abs(h-b)>10:h=b-.55*(w-z)
    y=ct+slope[0]*(u-x)+slope[1]*(w-z)+shift if not depth else max(h+shift,ct+slope[0]*(u-x)+slope[1]*(w-z)+1.7)
    if p and not depth:
     # Seat underside follows the actual curved cloth, with a fine tolerance at the contact face.
     tangent=ct+slope[0]*(u-x)+slope[1]*(w-z)
     y=max(dep,tangent-2.3)+shift+.11
    row.append(point(u,y,w))
   return row
  if not p:rows=[pad(r,t,h)for r,t,h in [(1.75,.085,0),(4.3,.095,0),(4.65,.57,0),(4.4,1.05,0),(3.55,1.37,0),(2.5,1.5,0),(2.4,.85,1),(2.25,1.25,1)]]
  if p:
   rows=[pad(r,t,h)for r,t,h in [(.28,.035,0),(.9,.069,0),(1.6,.088,0),(2.2,.115,0),(2.8,.15,0),(3.4,.18,0),(3.85,.21,0),(4.3,.23,0),(4.65,.58,0),(4.4,1.08,0),(3.55,1.34,0),(2.5,1.46,0),(2.4,.85,1),(2.25,1.2,1)]]
  for i in range(1,len(rows)):join(rows[i-1],rows[i],1 if (len(rows)-i)in (5,4,1)else 0,1 if sg<0 else 2)
  face(rows[0],0,1 if sg<0 else 2);face(rows[-1],0,1 if sg<0 else 2)
 # Captive central stud behind the original thread loop.
 rings=[]
 for depth,r in [(125.2,1.74),(126.35,2.18),(129.5,2.11),(133.9,1.78)]:
  row=[point(math.cos(a)*r,depth-.54*math.sin(a)*r,1323+math.sin(a)*r)for a in np.arange(32)*math.tau/32]
  if rings:join(rings[-1],row,0,4)
  rings.append(row)
 face(rings[0],0,4);face(rings[-1],0,4)
 # Hidden transverse yoke ties the two studs to the original ribbon arch.
 prev=None
 for x in np.linspace(-32,32,65):
  z=1323+x*3/32
  row=[]
  for j in range(16):
   a=j*math.tau/16;w=z+3.05*math.sin(a)
   q=lap(x,w)
   d0=126.55-.58*(w-1323)-.0026*x*x
   y=max(d0,q+1.65)+1.18*math.cos(a)
   row.append(point(x,y,w))
  if prev:join(prev,row,0,3)
  else:face(row,0,3)
  prev=row
 face(prev,0,3)
 me=B.meshes.new(k+' / 三点托架');me.from_pydata(vs,[],fs)
 me.materials.append(piece(sc,'Metal').data.materials[3]);me.materials.append(piece(sc,'Metal').data.materials[2])
 at=me.attributes.new('MountPart','INT','FACE');at.data.foreach_set('value',np.array(ids,'i'))
 for f,j in zip(me.polygons,slots):f.material_index=j;f.use_smooth=True
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 ob=B.objects.new(k+' / 左右贴片 · 短铆柱 · 后托梁',me);ob['id524']='Seat'
 ob.vertex_groups.new(name='V36-Rigid-Chest').add(list(range(len(vs))),1,'REPLACE')
 ob.modifiers.new('Skin','ARMATURE').object=arm
 return ob,stats
