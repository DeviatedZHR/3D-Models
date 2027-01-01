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
# Centre travel, upper return, upper-body amplitude, dress bridge (mm).
Q={1:(4.8,7.5,0.,0.),2:(6.,9.,4.35,1.28),3:(6.5,10.5,6.25,1.86)}
# exponent for signed cosine/sine profile, width, height and inner lip.
R={1:(.985,.977,1.027,1.3),2:(1.128,.967,1.048,2.1),3:(.745,.953,1.058,2.45)}
def body(ob,idx):
 n=get(ob);q=xyz(ob);x,d,z=q.T;u=abs(x);delta=0*q
 _,_,a,extra=Q[idx]
 # Front only. Keep clavicles, side seams, lower contour and shoulder joint intact.
 front=smooth((d-19)/23)*smooth((90-u)/34)*smooth((1383-z)/26)*smooth((z-1270)/37)
 if n in ['0972','Dress','0940']:
  arc=np.exp(-((z-1338)/36)**2)*(.34+.66*smooth(u/33))*np.exp(-((u-29)/36)**2)
  bridge=np.exp(-((z-1340)/31)**2-(u/26)**2)
  delta[:,1]=front*(a*arc+extra*bridge*(1. if n=='Dress' else .46 if n=='0940' else 0.))
  if n=='0940':delta[:,1]= -.68*front*smooth((14-u)/7)*np.exp(-((z-1306)/4)**2)*smooth((d-121)/2.5)*smooth((x-1)/3)
  if n!='0940':delta[:,2]=front*a*.119*arc
 elif n=='0937':
  # Preserve the pads; turn the hidden return of the fold inward below the bridge.
  delta[:,1]=-min(Q[idx][0],6.0)*1.17*front*smooth((34-u)/17)*smooth((d+.58*(z-1322)-104)/13)*smooth((d+.58*(z-1322)-112)/7)*(.29+.71*smooth((z-1303)/6))
 apply(ob,delta,'V527_Q%d'%idx)
 return np.round(np.abs(delta).max(0),4).tolist()
def travel(x,z,idx):
 b,h,_,_=Q[idx];u=abs(x)
 # Socket and H0 arch travel as a unit. Taper before anchored studs.
 upper=smooth((z-1330)/26)
 t=(b+(h-b)*upper)*(1.-smooth((u-18.)/(10.+upper*12.)))*smooth((z-1297)/10)
 return t
def shift(ob,idx):
 n=get(ob);q=xyz(ob);x,d,z=q.T;delta=0*q
 if n=='0950':
  delta[:,1]=-3.25*smooth((z-1270)/23)*smooth((25-abs(x))/11)
  apply(ob,delta)
  return
 if n in ['0948','0949']:
  t=Q[idx][0]*smooth((z-1301)/5.3)
 elif n=='Seat':
  t=Q[idx][0]*(1.-smooth((abs(x)-15)/11))
 else:
  t=travel(x,z,idx)
  lab=parts(ob.data)
  t[lab==0]=Q[idx][0]
  t[lab==1]*=.67+.33*smooth((z[lab==1]-1310)/10)
  t*=1.-.48*smooth((abs(x)-12)/8)*smooth((z-1326)/10)*smooth((1350-z)/8)
 delta[:,1]=-t;delta[:,2]=-t*(.373884 if n!='Seat' else .373884*smooth((13-abs(x))/8))
 apply(ob,delta)
def parts(me):
 lab=np.zeros(len(me.vertices),'i')-1
 for f in me.polygons:lab[list(f.vertices)]=me.attributes['H21_part'].data[f.index].value
 assert lab.min()>=0
 return lab
def form(ob,r):
 if not r:return
 q=xyz(ob);p=q.copy();tags=parts(ob.data)
 power,sx,sz,lip=R[r]
 for i in (1,2):
  ids=np.flatnonzero(tags==i);n=160
  assert len(ids)==(8 if i==1 else 15)*n
  a=np.arange(n)*math.tau/n
  xx,zz=np.cos(a),np.sin(a)
  px=np.sign(xx)*abs(xx)**power;pz=np.sign(zz)*abs(zz)**power
  h=(3.15 if i==2 else 3.)*.82+1314
  base=ids.reshape(-1,n)
  for j,row in enumerate(base):
   rx=q[row[0],0];rz=q[row[40],2]-h
   w=0 if i==1 else smooth((46.658-rx)/11.0)
   p[row,0]=(rx*sx-w*lip)*px
   p[row,2]=h+(rz*sz-w*lip)*pz
   if i==1 and j in (3,4,5,6):
    p[row,0]=rx*px
    p[row,2]=h+rz*pz
  # Preserve the inclination of the section over its new perimeter.
  x,d,z=q[ids].T;dx=p[ids,0]-x;dz=p[ids,2]-z
  p[ids,1]+= -dz*(.41+.35*smooth((z-1311)/10)+.88*smooth((z-1323)/23))-.002*x*dx
  if i==1:
   p[ids,1]+= (3.2 if r==3 else 1.1)*smooth((abs(x)-11)/10)*smooth((z-1320)/10)
  if i==2:p[ids,1]+= .34 + (1.25 if r==3 else .45)*np.sin(2*np.tile(a,len(base)))**2
 # Shape only the roots of the wing blades. Do not change tip width.
 for i in [6,10,7,11]:
  ids=np.flatnonzero(tags==i);x,d,z=q[ids].T;f=smooth((49-abs(x))/18)
  p[ids,0]-=np.sign(x)*f*(.96 if i in (6,10) else .45)
  p[ids,2]+=f*.18*(z-1317.5)
  p[ids,1]+=f*.68
 for i in [4,5,9,13]:
  ids=np.flatnonzero(tags==i);x,d,z=q[ids].T
  p[ids,0]+=x*(.062+(.055 if i in (4,13) else 0))*smooth((z-1323)/13)
  p[ids,1]+=.48*smooth((z-1323)/7)
 # Lower ears. Cut the visual weight of the original closed loops.
 for i in [8,12]:
  ids=np.flatnonzero(tags==i);x,d,z=q[ids].T
  p[ids,0]-=np.sign(x)*1.5
  p[ids,2]+=.6
  p[ids,1]+=.6
 apply(ob,p-q)

def tree(ob):
 dg=C.evaluated_depsgraph_get()
 o=ob.evaluated_get(dg);me=o.data;me.calc_loop_triangles()
 p=[tuple((o.matrix_world@v.co)*1000) for v in me.vertices]
 return BVHTree.FromPolygons(p,[f.vertices[:] for f in me.loop_triangles],all_triangles=True)
def measure(t,x,z):
 p=t.ray_cast((x,-240,z),(0,1,0),240)[0]
 return -p.y if p else 0.
def seats(sc,old):
 C.window.scene=old;C.view_layer.update();orig=tree(piece(old,'0937'))
 C.window.scene=sc;C.view_layer.update();lap=tree(piece(sc,'0937'))
 ob=piece(sc,'Seat');q=xyz(ob);delta=0*q
 for i,(x,d,z) in enumerate(q[:1120]):
  f=1.-smooth(((i//40)%14-8)/4)
  change=measure(lap,x,z)-measure(orig,x,z)
  if abs(change)<6:delta[i,1]=change*f
 # Recess the crown of the yoke into the enamel without reducing rear clearance at the cloth.
 x,d,z=q.T;u=abs(x);isbeam=(np.arange(len(x))>=1120+128)
 delta[isbeam,1]-=(2.55*np.exp(-((x[isbeam]-23)/6.5)**2)+1.13*np.exp(-((x[isbeam]+20)/5.)**2))
 # Shorten only the top step of the right stud where it enters the metal.
 delta[560:1120,1]-=.94*smooth((np.arange(560)//40-10)/3)
 apply(ob,delta)
def checkpin(sc):
 tr={n:tree(piece(sc,n)) for n in ('Metal','0948','0949')}
 for z in range(1326,1285,-2):
  print('DEP',z,[round(max(measure(t,x,z)for x in np.linspace(-3.5,3.5,17)),2) for n,t in tr.items()])

def pendant(sc,k,idx):
 # Polished tapered tongue over the two ribbon roots. The H0 loop itself stays intact.
 metal=piece(sc,'Metal')
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 vs=[];fs=[];colors=[];uvs=[]
 for z,d,w,r in [(1320.4,141.3,2.40,2.5),(1317.2,142.9,3.08,2.92),(1313.1,144.0,3.15,2.9),(1309.,146.25,2.98,2.44),(1306.,148.3,2.82,2.1),(1302.1,152.7,.15,.47)]:
  for dx,dy in [(-1,.12),(-.86,.5),(-.065,.97),(.055,1),(.85,.48),(1,.12),(.75,-.22),(-.75,-.22)]:
   vs.append((w*dx/1000,-(d+r*dy)/1000,z/1000))
 for i in range(5):
  for j in range(8):
   a=i*8+j;b=i*8+(j+1)%8
   fs.append([a,b,b+8,a+8]);colors.append([.19,.38,.95,.66,.23,.125,.10,.18][j])
   u=.50+j*.033;v=.007+i*.009
   uvs.extend([(u,v),(u+.033,v),(u+.033,v+.009),(u,v+.009)])
 for j in (0,40):
  fs.append(list(range(j,j+8)));colors.append(.27)
  uvs.extend([(.84+j*.001+.015*math.cos(t*math.pi/4),.028+.015*math.sin(t*math.pi/4))for t in range(8)])
 me=B.meshes.new(k+' / 垂尖');me.from_pydata(vs,[],fs)
 if len(metal.data.materials)>4:me.materials.append(metal.data.materials[4])
 else:me.materials.append(metal.data.materials[0])
 uv=me.uv_layers.new(name='PMX_UV');uv.data.foreach_set('uv',np.array(uvs,'f').ravel())
 tone=me.color_attributes.new(name='V527_Alloy',type='FLOAT_COLOR',domain='CORNER')
 for f,col in zip(me.polygons,colors):
  for i in f.loop_indices:tone.data[i].color=(col,col*.93,col*.91,1)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 ob=B.objects.new(k+' / 中央垂尖',me);ob['id524']='Pin'
 ob.vertex_groups.new(name='V36-Rigid-Chest').add(list(range(len(vs))),1,'REPLACE')
 ob.modifiers.new('Skin','ARMATURE').object=arm
 metal.users_collection[0].objects.link(ob)

