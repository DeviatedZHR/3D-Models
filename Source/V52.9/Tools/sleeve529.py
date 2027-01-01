"""V52.9 dynamic garment-space anchors. Run setup once in the A pose before animating."""
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from validate import getid
def vertices(o):
 m=o.data;a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel());return a.astype(float)
def geom(o):
 m=o.data;m.calc_loop_triangles()
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 return vertices(o),f
def attr(o,name,data,kind='FLOAT'):
 me=o.data
 a=me.attributes.get(name)or me.attributes.new(name,kind,'POINT')
 a.data.foreach_set('value',np.ascontiguousarray(data,'i' if kind=='INT' else 'f').ravel())
 me.update()
class Rig:
 def __init__(self,o,label):
  self.o=o;self.g=g=bpy.data.node_groups.new(label,'GeometryNodeTree')
  mod=o.modifiers.new(label,'NODES');mod.node_group=g
  g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  self.depth={};self.rows={}
  self.geo=self.n('NodeGroupInput')
  self.pos=self.n('GeometryNodeInputPosition')
  self.nor=self.n('GeometryNodeInputNormal')
 def n(self,t,v={},j=0,**kwargs):
  n=self.g.nodes.new(t);d=0
  for k,y in kwargs.items():setattr(n,k,y)
  for a,y in v.items():
   if isinstance(y,bpy.types.NodeSocket):
    self.g.links.new(y,n.inputs[a]);d=max(d,self.depth[y.node.name]+1)
   else:n.inputs[a].default_value=y
  r=self.rows.get(d,0);self.rows[d]=r+1
  self.depth[n.name]=d;n.location=(205*d,-305*r)
  return n.outputs[j] if len(n.outputs) else None
 def field(self,key,kind='FLOAT'):return self.n('GeometryNodeInputNamedAttribute',{0:key},data_type=kind)
 def obj(self,o):return self.n('GeometryNodeObjectInfo',{0:o},4,transform_space='RELATIVE')
 def sample(self,ob,i,value=None):
  return self.n('GeometryNodeSampleIndex',{0:ob,1:self.pos if value is None else value,2:i},data_type='FLOAT_VECTOR',domain='POINT')
 def nearest(self,ob,p,x):
  return self.n('GeometryNodeSampleNearestSurface',{0:ob,1:x,3:p},data_type='FLOAT_VECTOR')
 def vec(self,t,x,y=None):
  v={0:x}
  if y is not None:v[3 if t=='SCALE' else 1]=y
  return self.n('ShaderNodeVectorMath',v,int(t in ['DOT_PRODUCT','LENGTH']),operation=t)
 def mul(self,x,y):return self.vec('SCALE',x,y)
 def add(self,*a):
  x=a[0]
  for v in a[1:]:x=self.vec('ADD',x,v)
  return x
 def sub(self,a,b):return self.vec('SUBTRACT',a,b)
 def norm(self,x):return self.vec('NORMALIZE',x)
 def cross(self,x,y):return self.vec('CROSS_PRODUCT',x,y)
 def dot(self,x,y):return self.vec('DOT_PRODUCT',x,y)
 def m(self,t,a,b):return self.n('ShaderNodeMath',{0:a,1:b},operation=t)
 def smooth(self,p,t=3):
  d=self.sub(p,self.pos)
  x=self.n('GeometryNodeBlurAttribute',{0:d,1:t,2:1.},data_type='FLOAT_VECTOR')
  return self.add(self.pos,x)
 def done(self,v):
  p=self.n('GeometryNodeSetPosition',{0:self.geo,2:v})
  self.n('NodeGroupOutput',{0:p})
 def clearance(self,target,p,gap,weight=1.,cap=.015):
  u=self.nearest(target,p,self.pos);n=self.norm(self.nearest(target,p,self.nor))
  dist=self.dot(self.sub(p,u),n)
  d=self.m('MINIMUM',cap,self.m('MAXIMUM',0.,self.m('SUBTRACT',gap,dist)))
  return self.add(p,self.mul(n,self.m('MULTIPLY',d,weight)))

def bindcloth(o,target,k,dg):
 p=vertices(o);x,f=geom(target.evaluated_get(dg))
 if k=='0954':
  tree=BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
  ids=[int(np.linalg.norm(x-q,axis=-1).argmin())for q in p[[158,370,0]]]
  a,b,c=x[ids];u=b-a;u/=np.linalg.norm(u)
  z=np.cross(u,c-a);z/=np.linalg.norm(z);y=np.cross(z,u)
  m=np.stack([u,y,z]);loc=(p-(a+b+c)/3)@m.T
  for i,key in enumerate('xyz'):attr(o,'S529_'+key,loc[:,i])
  g=Rig(o,'529 · 肩袖金饰');lt=g.obj(target)
  v,w,r=[g.sample(lt,i)for i in ids]
  u=g.norm(g.sub(w,v));nz=g.norm(g.cross(u,g.sub(r,v)));ny=g.cross(nz,u)
  org=g.mul(g.add(v,w,r),1./3.)
  pt=g.add(org,g.mul(u,g.field('S529_x')),g.mul(ny,g.field('S529_y')),g.mul(nz,g.field('S529_z')))
  out=g.clearance(lt,pt,.0015,1.,.015)
  g.done(out)
  return dict(driver=getid(target),vertices=len(p),ref=ids)
 tree=BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
 tris=[];w=[];ds=[]
 for v in p:
  q,n,i,d=tree.find_nearest(v);tri=f[i];P=x[tri];a,b=P[1:]-P[0]
  u,l=np.linalg.lstsq(np.array([a,b]).T,np.array(q)-P[0],rcond=None)[0]
  tris.append(tri);w.append([1-u-l,u,l]);ds.append(float((v-q)@np.asarray(n)))
 dd=np.asarray(ds)
 h=.00047+.28*np.clip(dd,0,.0025) if k=='0000' else .0009+.66*np.clip(dd,0,.012)
 g=Rig(o,'529 · 织绣贴袖' if k=='0000' else '529 · 右袖扣附着')
 ref=g.obj(target);pos=[];norm=[]
 for i in range(3):
  name='S529_i'+str(i);attr(o,name,np.asarray(tris)[:,i],'INT');idx=g.field(name,'INT')
  name='S529_w'+str(i);attr(o,name,np.asarray(w)[:,i]);a=g.field(name)
  pos.append(g.mul(g.sample(ref,idx),a))
  norm.append(g.mul(g.sample(ref,idx,g.nor),a))
 attr(o,'S529_h',h)
 pt=g.add(*pos,g.mul(g.norm(g.add(*norm)),g.field('S529_h')))
 pt=g.smooth(pt,4 if k=='0954' else 2)
 g.done(g.clearance(ref,pt,.00037 if k=='0000' else .00065,cap=.0035))
 return dict(driver=getid(target),vertices=len(p),height_mm=(np.array([h.min(),h.max()])*1000).tolist())

def brooch(o,lapel,coat,dg):
 p=vertices(o);l=vertices(lapel.evaluated_get(dg));c=vertices(coat.evaluated_get(dg))
 a=l[49]*.43+l[48]*.57;b=c[190]
 axis=a-b;axis/=np.linalg.norm(axis)
 front=np.array([0.,-1.,0.]);z=np.cross(axis,front);z/=np.linalg.norm(z);y=np.cross(z,axis)
 m=np.stack([axis,y,z]);loc=(p-(a+b)/2)@m.T
 for i,key in enumerate('xyz'):attr(o,'S529_'+key,loc[:,i])
 g=Rig(o,'529 · 领缘肩扣双点定向');lt=g.obj(lapel);ct=g.obj(coat)
 v=g.add(g.mul(g.sample(lt,49),.43),g.mul(g.sample(lt,48),.57));w=g.sample(ct,190)
 u=g.norm(g.sub(v,w));nz=g.norm(g.cross(u,(0.,-1.,0.)));ny=g.cross(nz,u)
 h=g.dot(u,(1.,0.,0.))
 r=g.m('MINIMUM',1.,g.m('MAXIMUM',0.,g.m('MULTIPLY',1.,g.m('ADD',h,.69))))
 origin=g.add(g.mul(g.add(v,w),.5),(-.001,-.0012,0.),g.mul((-.0068,-.0004,-.0028),r))
 g.done(g.add(origin,g.mul(u,g.field('S529_x')),g.mul(ny,g.field('S529_y')),g.mul(nz,g.field('S529_z'))))
 return dict(driver=['0937','0940'],width=float(np.linalg.norm(a-b)*1000),vertices=len(p))

def collar(o,skin,seam):
 p=vertices(o)*1000;x=np.abs(p[:,0]);y=p[:,1];z=p[:,2]
 def ss(t):
  r=np.clip(t,0.,1.);return r*r*(3-2*r)
 w=ss((x-85)/14)*ss((180-x)/22)*ss((y+84)/34)*ss((112-y)/35)*ss((z-1305)/28)
 ref=vertices(seam)*1000
 linked=np.min(np.linalg.norm(p[:,None,:]-ref[None,:,:],axis=-1),axis=1)<.01
 w[linked]=0.
 attr(o,'S529_safety',w)
 g=Rig(o,'529 · 肩峰与翻领间隙')
 t=g.obj(skin);k=g.field('S529_safety')
 q=g.clearance(t,g.pos,.0034,k,.022)
 q=g.add(g.pos,g.mul(g.sub(g.smooth(q,3),g.pos),k))
 q=g.clearance(t,q,.0014,k,.022)
 g.done(q)
 return dict(mask=int((w>0).sum()))
def sleeve(o,skin):
 p=vertices(o)*1000;x=np.abs(p[:,0]);y=p[:,1];z=p[:,2]
 def ss(t):
  r=np.clip(t,0.,1.);return r*r*(3-2*r)
 w=ss((x-139)/37)*ss((390-x)/52)*ss((z-1060)/80)
 attr(o,'S529_safety',w)
 g=Rig(o,'529 · 上臂活动量')
 t=g.obj(skin);k=g.field('S529_safety')
 q=g.clearance(t,g.pos,.0047,k,.024)
 g.done(q)
 return dict(mask=int((w>0).sum()))
def setup(sc):
 C=bpy.context;C.window.scene=sc;C.view_layer.update();dg=C.evaluated_depsgraph_get()
 o={getid(b):b for b in sc.objects if b.type=='MESH'}
 r={}
 for i in ['0938','0939']:r[i]=sleeve(o[i],o['0972'])
 r['0937']=collar(o['0937'],o['0972'],o['0943'])
 C.view_layer.update();dg=C.evaluated_depsgraph_get()
 for i,j in [('0954','0939'),('0000','0938')]:
  r[i]=bindcloth(o[i],o[j],i,dg)
 C.view_layer.update();dg=C.evaluated_depsgraph_get()
 r['0958']=brooch(o['0958'],o['0937'],o['0940'],dg)
 C.view_layer.update()
 return r
def bake(sc,frames):
 return {'updated':'geometry nodes, evaluated on demand'}
