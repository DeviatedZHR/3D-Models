"""Produce a metrically faithful glTF, matching web render buffer and signed sparse deformation streams."""
import numpy as np, gzip, json, csv, struct, hashlib
from scipy.spatial.transform import Rotation
from pathlib import Path
D=Path(__file__).resolve().parent;X=D/'intermediate';A=D.parent/'Site/assets'
def load(p):return json.loads(p.read_text('utf8'))
def encode(s):return json.dumps(s,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode('utf8')
def store(p,data):
 t=p.with_suffix('.part')
 t.write_bytes(data);t.replace(p)
 print(p.name,len(data),flush=True)
def zipraw(raw):return gzip.compress(raw,6,mtime=0)
def unit(x):return x/np.maximum(1.e-15,np.linalg.norm(x,axis=-1,keepdims=True))
def quat(x):return Rotation.from_matrix(x.reshape(-1,3,3)).as_quat().reshape(x.shape[:-2]+(4,))
def trs(world):
 out=world.copy()
 for i,part in enumerate(rig):
  j=part['parent']
  if j>=0:out[:,i]=np.linalg.inv(world[:,j])@world[:,i]
 q=quat(out[:,:,:3,:3])
 for t in range(1,len(q)):q[t,(q[t]*q[t-1]).sum(-1)<0]*=-1
 return q,out[:,:,:3,3]
data=np.load(X/'vertices.npz');v=data['v'];bind=data['bind']
legacy=load(A/'legacy.json');stage=load(X/'skeleton.json')
rig=stage['rig'];n=len(v);draw=legacy['draw']
groups=[];count=0
for cmd in draw:
 tri=data[cmd['name']].ravel().astype('<u4')
 cmd.update(start=count,count=len(tri))
 groups.append(tri);count+=len(tri)
I=np.concatenate(groups)
P=v[:,:3];N=unit(v[:,3:6]);T=v[:,6:8].copy();T[:,1]=1-T[:,1];W=np.rint(v[:,12:16]*65535).astype('i')
W[np.arange(n),W.argmax(1)]+=65535-W.sum(1)
assert W.min()>=0 and W.max()<=65535
tri=I.reshape(-1,3)
a,b,c=tri.T
dx=P[b]-P[a];dy=P[c]-P[a]
du=T[b]-T[a];dv=T[c]-T[a]
det=du[:,0]*dv[:,1]-du[:,1]*dv[:,0]
x=unit((dx*dv[:,1,None]-dy*du[:,1,None])*np.sign(det[:,None]))
tangent=np.zeros_like(P)
for index in (a,b,c):np.add.at(tangent,index,x)
tangent-=N*(N*tangent).sum(1,keepdims=True)
bad=np.linalg.norm(tangent,axis=1)<1e-7
tangent[bad]=np.cross(np.eye(3)[np.argmin(abs(N[bad]),1)],N[bad])
tan=np.c_[unit(tangent),-v[:,22]]
buf=np.zeros((n,36),'u1')
for offset,array,typ in ((0,P,'<f4'),(12,T,'<f4'),(20,np.rint(N*127),'i1'),(24,v[:,8:12],'u1'),(28,W,'<u2')):
 field=np.ascontiguousarray(array,dtype=typ).view('u1').reshape(n,-1)
 buf[:,offset:offset+field.shape[1]]=field
mesh={"name":"Keystone","primitives":[]}
nodes=[];accessors=[];views=[];materials=[]
binary=bytearray()
def add(a,**kw):
 while len(binary)%4:binary.append(0)
 arr=np.ascontiguousarray(a)
 views.append(dict(buffer=0,byteOffset=len(binary),byteLength=arr.nbytes,**kw));binary.extend(arr.tobytes())
 return len(views)-1
def acc(view,typ,dtype,count,byteOffset=0,**kw):
 accessors.append(dict(bufferView=view,byteOffset=byteOffset,count=count,componentType=dtype,type=typ,**kw));return len(accessors)-1
view=add(buf,byteStride=36,target=34962)
attrs=dict(POSITION=acc(view,'VEC3',5126,n,min=P.min(0).tolist(),max=P.max(0).tolist()),TEXCOORD_0=acc(view,'VEC2',5126,n,12),NORMAL=acc(view,'VEC3',5120,n,20,normalized=True),JOINTS_0=acc(view,'VEC4',5121,n,24),WEIGHTS_0=acc(view,'VEC4',5123,n,28,normalized=True))
attrs['TANGENT']=acc(add(np.rint(tan*127).astype('i1'),target=34962),'VEC4',5120,n,normalized=True)
uv1=v[:,16:18].copy();uv1[:,1]=1-uv1[:,1]
attrs['TEXCOORD_1']=acc(add(uv1,target=34962),'VEC2',5126,n)
attrs['COLOR_0']=acc(add(np.rint(np.clip(v[:,18:22],0,1)*65535).astype('<u2'),target=34962),'VEC4',5123,n,normalized=True)
indices=add(I,target=34963)
for i,cmd in enumerate(draw):
 ip=acc(indices,'SCALAR',5125,cmd['count'],cmd['start']*4)
 mesh['primitives'].append(dict(attributes=attrs,indices=ip,material=i))
 mode='BLEND'if cmd['kind']==9 else 'OPAQUE'
 m=dict(baseColorFactor=cmd['base'],metallicFactor=cmd['params'][1],roughnessFactor=cmd['params'][0])
 materials.append(dict(name=cmd['name'],alphaMode=mode,pbrMetallicRoughness=m,doubleSided=True,extras={'slot':cmd['slot'],'sourceMap':legacy['tex'][cmd['paint']] if cmd['paint']>=0 else ''}))
inv=acc(add(np.linalg.inv(bind).transpose(0,2,1).astype('<f4')),'MAT4',5126,len(rig))
rot,loc=trs(bind[None,...])
for i,bone in enumerate(rig):
 node=dict(name=bone['name'],translation=loc[0,i].tolist(),rotation=rot[0,i].tolist())
 children=[j for j,b in enumerate(rig)if b['parent']==i]
 if children:node['children']=children
 nodes.append(node)
nodes.append(dict(name='Keystone',rotation=[-2**-.5,0,0,2**-.5],children=[0]))
nodes.append(dict(name='KeystoneLOD0',mesh=0,skin=0))
glb=dict(asset=dict(version='2.0',generator='Keystone V42 / local research',copyright='Original rights and credits in Source/Credits. Personal, non-commercial study only.'),extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[156,157])],nodes=nodes,meshes=[mesh],materials=materials,skins=[dict(joints=list(range(156)),skeleton=0,inverseBindMatrices=inv)],bufferViews=views,accessors=accessors,extras=dict(keystoneRig='model.json',sparseCorrectives='motion.gz',baseVertexOrder='Blender Z-up, metres, converted to Y-up at Keystone parent',objects=stage['objs']))
M=np.load(X/'skin.npy')
animM=M[18:183];nf=len(animM)
rot,loc=trs(animM@bind)
sample=np.arange(nf,dtype='<f4')/24
ts=acc(add(sample),'SCALAR',5126,nf,min=[0.0],max=[float(sample[-1])])
channels=[];samplers=[]
for i in range(156):
 for path,typ,src in [('translation','VEC3',loc),('rotation','VEC4',rot)]:
  vi=acc(add(src[:,i].astype('<f4')),typ,5126,nf)
  channels.append(dict(sampler=len(samplers),target=dict(node=i,path=path)))
  samplers.append(dict(input=ts,output=vi,interpolation='LINEAR'))
glb['animations']=[dict(name='Web_719_883',samplers=samplers,channels=channels)]
glb['buffers']=[dict(byteLength=len(binary))]
while len(binary)%4:binary.append(0)
head=encode(glb)
head+=b' '*((-len(head))%4)
archive=struct.pack('<4s4I',b'glTF',2,28+len(head)+len(binary),len(head),0x4E4F534A)+head+struct.pack('<2I',len(binary),0x004E4942)+binary
store(D/'Keystone42.glb',archive);store(A/'character.glb.gz',zipraw(archive))
# Sparse shape deltas. For the nonrigid corrections choose a source-unit quantizer per key.
sh=np.load(X/'shapes.npz');co=np.load(X/'coeff.npz')
fitnames=sorted(k for k in sh.files if '_Fit_' in k)
facekeys=[k for k in sh.files if k not in fitnames]
hasFace={k.split('_',2)[2]:np.zeros(576,'f')for k in facekeys}
for k in facekeys:
 if np.max(np.abs(co[k]))>0:
  op=k.split('_',2)[2];assert not hasFace[op].any() or abs(co[k]-hasFace[op]).max()<.00001
  hasFace[op]=co[k]
weights=np.stack([co[k]for k in fitnames]).astype('<f4')
assert weights.shape==(366,576) and weights.min()<-.999
indices=[];deltas=[];morph=[];of=0
def emit(k,rows,side=0):
 global of
 if not len(rows):morph.append([k,side,of,0,0]);return
 ids=rows[:,0].astype('<u4');d=rows[:,1:]
 step=max(1.25e-6 if isinstance(k,int) else 5e-8,float(abs(d).max())/32767)
 q=np.rint(d/step).astype('<i2')
 keep=np.any(q!=0,axis=1)
 ids=ids[keep];q=q[keep]
 morph.append([k,side,of,len(ids),step])
 indices.append(ids);deltas.append(q);of+=len(ids)
for i,k in enumerate(fitnames):emit(i,sh[k])
for k in facekeys:
 op=k.split('_',2)[2];a=sh[k]
 if op in ['Blink','HappyLid','LidArc','LookUp','LookDown']:
  for side in (-1,1):emit(op,a[(P[a[:,0].astype(int),0]>=0)==(side==1)],side)
 else:emit(op,a)
q=quat(M[:,:,:3,:3])
anim=np.concatenate((q,(M@bind)[:,:,:3,3]),2).astype('<f4')
def write(full):
 A0=701 if full else 719;B=1276 if full else 883
 dates=slice(A0-701,B-700)
 payload=bytearray();seg={}
 def block(k,v,pred=0):
  v=np.ascontiguousarray(v)
  if pred:
   y=v.view('u1').reshape(len(v),-1);x=y-np.roll(y,1,axis=0);x[0]=y[0];v=x.T
  while len(payload)%4:payload.append(0)
  seg[k]=[len(payload),v.nbytes];payload.extend(v.tobytes())
 block('animation',anim[dates]);block('fitWeights',weights[:,dates])
 block('morphIds',np.concatenate(indices),1);block('morphVec',np.concatenate(deltas),1)
 h=dict(rig=rig,objs=stage['objs'],start=A0,end=B,n=n,bones=156,tex=legacy['tex'],draw=draw,segments=seg,morphs=morph,bytes=len(payload),tri=len(I)//3,faceAction={k:c[dates].tolist()for k,c in hasFace.items()if c.any()},fitNames=fitnames,shapeSource=stage['filename'],assetHash=hashlib.sha256(archive).hexdigest())
 store(A/('full.json'if full else 'model.json'),encode(h))
 store(A/('full.gz'if full else 'motion.gz'),zipraw(payload))
write(False);write(True)
print("Total glyphs",of,weights.min(),weights.max())

