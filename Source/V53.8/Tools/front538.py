import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ctx538 import *
from sleeve536b import key
def field(oo):
 dg=C.evaluated_depsgraph_get()
 p,f=geom(oo['0972'],dg)
 q,t=geom(oo['Dress'],dg)
 G=np.arange(-46,93,2)*np.pi/180; Z=np.arange(1100,1382,2)
 def cast(v,tri):
  # World mm. Cross section fan on each side independently, before projecting garment controls.
  tri=tri[np.all(abs(v[tri,0])<137,axis=1)]
  tr=tree(v,tri)
  R=np.zeros((2,len(G),len(Z)))
  for j,sg in enumerate([-1,1]):
   for h,g in enumerate(G):
    d=(sg*np.sin(g),-np.cos(g),0)
    for l,z in enumerate(Z):
     v,_,_,r=tr.ray_cast((sg*42,-53,z),d,165)
     if r and r>9:R[j,h,l]=r
  return R
 def smooth(a,n):
  for i in range(n):
   a=np.pad(a,[(0,0),(1,1),(1,1)],'edge')
   a=(4*a[:,1:-1,1:-1]+a[:,:-2,1:-1]+a[:,2:,1:-1]+a[:,1:-1,:-2]+a[:,1:-1,2:])*.125
  return a
 P=cast(p,f);W=cast(q,t)
 # Suppress spurious inboard secondary ray hits and use the garment envelope for unsupported sections.
 Zz=Z[None,None,:]; Ga=G[None,:,None]
 good=(P>0)&(W>0)
 D=np.where(good,np.clip(W-P,-3,14),0)
 D=smooth(D,10)
 base=smooth(np.where(W>0,W,P),8);skin=smooth(np.where(good,W-D,base),7)
 if False:
  for a in [0,10,24,40,52,62,72]:
   i=np.argmin(abs(G-a*np.pi/180));print('fan',a,np.stack([V[1,i,40:117:6] for V in (P,W,skin)]).round(1).tolist(),flush=True)
 def sample(x,d,z,arr):
  a=np.arctan2(x-42,d-53)
  s=np.clip((a-G[0])/(G[1]-G[0]),0,len(G)-1.000001)
  r=np.clip((z-Z[0])/2,0,len(Z)-1.000001);i=s.astype(int);j=r.astype(int);u=s-i;v=r-j
  m=(X>=0).astype(int)
  return ((1-u)*((1-v)*arr[m,i,j]+v*arr[m,i,j+1])+u*((1-v)*arr[m,i+1,j]+v*arr[m,i+1,j+1]))
 def fit(v,n):
  nonlocal X
  X,y,z=v.T;x=abs(X);d=-y
  R=np.hypot(x-42,d-53);r=np.maximum(R,.001);a=np.arctan2(x-42,d-53)
  S=sample(x,d,z,skin);W0=sample(x,d,z,base)
  # Restore the inner arc, retain a soft fabric bridge in the centre.
  g=sm(z,1130,1210)*sm(z,1340,1300)*sm(d,56,96)*sm(x,5,32)
  whiter=np.maximum(S+2.55,W0-7.4)
  if n=='Dress':
   step=np.clip(R-whiter,0,6.5)*g*.79
  else:
   # Smooth turn towards side underarm. The opening's facing is carried as a unit.
   whiter=W0-(W0-whiter).clip(0,8)*g*.72
   target=whiter+3.7+2*sm(a,.40,1.00)+4.6*sm(z,1230,1175)+2.*sm(z,1270,1320)
   outer=sm(z,1180,1247)*sm(z,1323,1284)*sm(d,109,146)*sm(x,18,45)
   outer*=sm(a,1.35,.9)
   step=np.clip(R-target,0,48)*outer*.86
   step*=1-.58*sm(x,65,37)*sm(z,1180,1235)*sm(z,1285,1255)*(.28+.72*(X<0))
  off=np.c_[-np.sign(X)*(x-42)/r*step,(d-53)/r*step,z*0]
  if n=='0940':
   # Distribute material along the transverse arc rather than compressing the outer turn into a single short edge.
   side=sm(x,72,107)*sm(z,1190,1244)*sm(z,1323,1292)*sm(d,122,144)
   size=curve(x,[60,75,82,97,112,124,130,141],[0,1.2,2.9,8.6,13.6,13.3,10.5,0])
   nx=x-size
   nd=curve(nx,[55,66,78,90,100,111,120,131,144],[149,146.4,142,136.3,131,124.5,117,103,82])
   nd+=curve(z,[1190,1227,1252,1270,1282,1298,1313,1340],[-19,-10,-1.1,0,-.45,-4.5,-13,-27])
   off[:,:2]=off[:,:2]*(1-side[:,None])+np.c_[-np.sign(X)*size,d-nd]*side[:,None]
   # Continue smoothly to the sleeve bed, spreading the last three rows.
   sweep=sm(x,117,130)*sm(z,1198,1240)*sm(z,1316,1296)*sm(d,103,120)
   nx=curve(d,[92,111,120,124,132,143,152],[134,130,127,126,122,119,114])
   nd=curve(d,[92,111,120,124,132,143,152],[91,103,110,112,116,121,126])
   dz=sm(z,1254,1218)
   x1=nx-6*dz-.45*(132-x)
   y1=nd-2.1*dz+.36*(132-x)
   off[:,:2]=off[:,:2]*(1-sweep[:,None])+np.c_[np.sign(X)*(x1-x),d-y1]*sweep[:,None]
  return off
 X=None
 return fit
def apply(sc,oo,src,mode=1):
 activate(sc,0);fit=field(oo)
 for n in ['Dress','0940']:
  o=oo[n];v,f,m=indexed(o,C.evaluated_depsgraph_get());d=fit(v,n)
  d*=mode
  if n=="Dress" and (T8/"ease538.npy").exists():d*=np.load(T8/"ease538.npy")[:,None]
  if n=='Dress':
   key(o,d).name='V53.8 · 白裙贴合'
  else:
   arm=next(m.object for m in oo['0972'].modifiers if m.type=='ARMATURE')
   fixed=.68*sm(abs(v[:,0]),68,103)
   key(o,d*fixed[:,None]).name='V53.8 · 肩胸外弧'
   d=d*(1-fixed[:,None])
   for sg,lab in ((1,'L'),(-1,'R')):
    a=key(o,d*(sg*v[:,0]>0)[:,None]);a.name='V53.8 · 前片放量 '+lab
    drv=a.driver_add('value').driver
    for name,bon in [('el','Forearm_1'),('sh','UpperArm_1')]:
     b=drv.variables.new();b.name=name;b.type='TRANSFORMS';t=b.targets[0];t.id=arm;t.bone_target='DEF-'+bon+'.'+lab
     t.transform_type='LOC_Z';t.transform_space='WORLD_SPACE'
    drv.expression='0.605+0.395*cos(3.14159265*min(1,max(0,(el-sh+0.11)/0.24)))'
   # Let the new cloth surface determine the normal at the turn, retaining split normals elsewhere.
   mesh=o.data
   if mesh.has_custom_normals:
    normals=np.empty((len(mesh.loops),3),'f');mesh.corner_normals.foreach_get('vector',normals.ravel())
    ix=np.empty(len(normals),'i');mesh.loops.foreach_get('vertex_index',ix)
    x,y,z=v[ix].T
    normals[(y<-63)&(z>1150)&(z<1340)&(abs(x)>22)]=0
    mesh.normals_split_custom_set(normals.tolist());mesh.update()
  o.update_tag()
  print(n,'moved',sum(k.lens(d)>.1),'max',k.lens(d).max(),'custom normals',o.data.has_custom_normals,flush=True)
 activate(sc,0);C.view_layer.update()
def relax(sc,oo,src):
 import cloth538 as cl
 activate(sc,0);o=oo['0940'];p=indexed(o,C.evaluated_depsgraph_get())[0];x,y,z=p.T
 weight=sm(abs(x),62,95)*sm(-y,80,101)*sm(z,1185,1230)*sm(z,1330,1300)
 cl.attr(o,'V538_rest',p/1000.,'FLOAT_VECTOR')
 cl.attr(o,'V538_weight',weight*.76)
 for j in range(8):cl.setup(o,'胸侧'+str(j+1),src)
 activate(sc,0)
if __name__=='__main__':
 s,oo,src=begin();apply(s,oo,src)
 for f in (0,171,37,130,140,160,85):
  e,tr,logs=chk(s,oo,f)
  print("drive", [round(a.value,3) for a in list(oo["0940"].data.shape_keys.key_blocks)[-2:]])
  print('hit',f,logs,flush=True)
  if not f:
   print('gaps',metrics(tr),flush=True)
   for tag in ['0940','Dress']:
    v,t,h=indexed(oo[tag],C.evaluated_depsgraph_get());np.savez(U8/(tag+'-try.npz'),v=v,f=t)
