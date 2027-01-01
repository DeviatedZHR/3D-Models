"""Validate the actual CharacterLoader.js output against armature-evaluated mesh samples.
Run probe.mjs first. No browser throughput or frame time is inferred here.
"""
import bpy, numpy as np, csv, json, hashlib, struct
from pathlib import Path
D=Path(__file__).resolve().parent; X=D/'intermediate'; A=D.parent/'Site/assets'
def read(p):return json.loads(p.read_text('utf8'))
def blob(name,tag,dt):return np.fromfile(X/f'{name}_{tag}.bin',dt)
class Variant:
 def __init__(self,name,path):
  self.name=name;self.meta=d=read(A/path)
  v=blob(name,'V','u1').reshape(-1,36)
  def cols(i,n,t):return v[:,i:i+n].copy().view(t)
  self.pos=cols(0,12,'<f4');self.uv=cols(12,8,'<f4')
  self.weights=cols(28,8,'<u2').astype('f')/65535
  self.index=cols(24,4,'u1')
  self.tri=blob(name,'I','<u4')
  self.normals=cols(20,3,'i1').astype('f')/127
  self.pivot=np.array([b['pivot']for b in d['rig']],'f')
  self.channels=np.empty((len(d['morphs']),d['end']-d['start']+1),'f')
  self.fit=blob(name,'weights','<f4').reshape(366,-1)
  self.ids=blob(name,'ids','<u4');self.vec=blob(name,'del','<i2').astype('f').reshape(-1,3)
  for i,(key,side,at,n,step)in enumerate(d['morphs']):
   self.channels[i]=self.fit[key] if isinstance(key,int) else d['faceAction'].get(key,0)
   self.vec[at:at+n]*=step
  self.pose=blob(name,'anim','<f4').reshape(-1,156,7)
 def evaluate(self,f):
  i=f-self.meta['start']
  anim=self.pose[i]
  x,y,z,w=anim[:,:4].T;l=2/(x*x+y*y+z*z+w*w)
  R=np.stack((1-l*(y*y+z*z),l*(x*y-z*w),l*(x*z+y*w),l*(x*y+z*w),1-l*(x*x+z*z),l*(y*z-x*w),l*(x*z-y*w),l*(y*z+x*w),1-l*(x*x+y*y)),axis=1).reshape(-1,3,3)
  trans=anim[:,4:]-np.einsum('nij,nj->ni',R,self.pivot)
  dt=np.zeros_like(self.pos)
  for k,(key,side,at,n,step) in enumerate(self.meta['morphs']):
   amount=self.channels[k,i]
   if not amount or not n:continue
   span=slice(at,at+n);idx=self.ids[span]
   dt[idx]+=self.vec[span]*amount
  p=dt+self.pos;out=np.zeros_like(p)
  for col in range(4):
   ids=self.index[:,col];wt=self.weights[:,col]
   if col==0:out+=wt[:,None]*(np.einsum('nij,nj->ni',R[ids],p)+trans[ids]);continue
   mask=wt>0;j=ids[mask]
   out[mask]+=wt[mask,None]*(np.einsum('nij,nj->ni',R[j],p[mask])+trans[j])
  return out
old=Variant('old','legacy.json')
web=Variant('common','model.json')
full=Variant('full','full.json')
assert np.array_equal(full.fit[:,18:183],web.fit) and np.array_equal(full.pose[18:183],web.pose)
assert np.array_equal(full.vec,web.vec) and np.array_equal(full.ids,web.ids)
assert np.array_equal(full.pos,web.pos) and np.array_equal(full.tri,web.tri)
assert len(web.tri)==427365 and len(web.meta['rig'])==156
st=read(X/'skeleton.json')
archive=(D/'Keystone42.glb').read_bytes()
assert hashlib.sha256(archive).hexdigest()==web.meta['assetHash']
jn=struct.unpack_from('<I',archive,12)[0]
glb=json.loads(archive[20:20+jn])
def acc(i,dt,count):
 a=glb['accessors'][i];v=glb['bufferViews'][a['bufferView']]
 return np.frombuffer(archive,dt,count=a['count']*count,offset=28+jn+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,count)
rig=glb['skins'][0]
bind=acc(rig['inverseBindMatrices'],'<f4',16).reshape(-1,4,4).transpose(0,2,1)
rest=np.load(X/'vertices.npz');v=rest['v']
assert all(glb['nodes'][j]['name']==b['name']for j,b in enumerate(web.meta['rig']))
assert all(i in glb['nodes'][b['parent']]['children']for i,b in enumerate(web.meta['rig'])if b['parent']>=0)
attrs=glb['meshes'][0]['primitives'][0]['attributes']
assert np.array_equal(v[:,:3],web.pos)
uv1=acc(attrs['TEXCOORD_1'],'<f4',2).copy();uv1[:,1]=1-uv1[:,1]
colors=acc(attrs['COLOR_0'],'<u2',4).astype('f')/65535
tgs=acc(attrs['TANGENT'],'i1',4).astype('f')/127
assert np.max(abs(np.linalg.norm(tgs[:,:3],axis=1)-1))<.01 and np.all(np.abs(tgs[:,3])==1)
cos=np.sum(web.normals*v[:,3:6],axis=1)/np.maximum(1.e-8,np.linalg.norm(web.normals,axis=1)*np.linalg.norm(v[:,3:6],axis=1))
norm=np.rad2deg(np.arccos(cos.clip(-1,1)))
assert np.all(web.index==v[:,8:12]) and np.max(abs(web.weights.sum(1)-1))<1.e-6
jointErr=np.linalg.norm(web.pose[:,:,4:]-old.pose[:,:,4:],axis=2)*1000
rawImports=read(D/'glb_import.json');names=[b['name']for b in web.meta['rig']]
ids=[names.index(n)for n in ['Root','DEF-Wrist.L','DEF-Wrist.R','DEF-Head']]
R0={int(k):np.asarray(w)for k,w in rawImports['root'].items()}
offs=[(max(np.max(np.linalg.norm(web.pose[f-j,ids,4:]-w,axis=1))for f,w in R0.items()if f>=1 and f<165),j)for j in [0,1]]
importDelta,clipStart=min(offs)
assert importDelta<.0001,(importDelta,clipStart)
record=dict(filename=st['filename'],gltfSha=web.meta['assetHash'],triangleCount=len(web.tri)//3,splitCount=len(web.pos),vertexCount=sum(m['src']for m in st['objects'].values()),materialCount=len(web.meta['draw']),weights=float(abs(web.weights-v[:,12:16]).max()),UV0=float(abs(web.uv-v[:,6:8]).max()),UV1=float(abs(uv1-v[:,16:18]).max()),color=float(abs(colors-v[:,18:22]).max()),normal=np.percentile(norm,[50,95,100]).tolist(),maxBindInverse=float(abs(np.linalg.inv(rest['bind'])-bind).max()),jointPeakVsLegacy=float(jointErr.max()),jointRmsVsLegacy=float(np.sqrt((jointErr**2).mean())),curveDeltaVsLegacy=float(abs(web.fit-old.fit).max()),importFirst=clipStart,glbBonesMM=float(importDelta*1000),commonMorphActual=int(np.sum([isinstance(m[0],int)and m[3]>0 for m in web.meta['morphs']])),negative=int((full.fit<0).sum()),negativeWeb=int((web.fit<0).sum()),thumbs=[736,758,1057,1058])
record['inputs']={k:float(full.fit[web.meta['fitNames'].index('Game_'+k[4:8]+'_'+k),f-701])*100 for f,k in [(736,'Fit_0938_01'),(758,'Fit_0538_01'),(1057,'Fit_0946_00'),(1058,'Fit_0538_00')]}
print('decoder stats',record,flush=True)
seq=next(D.parent.glob('*-V42-游戏运行版.blend'))
record['currentDigest']=hashlib.sha256(seq.read_bytes()).hexdigest()
record['sourceDigest']=st['digest']
bpy.ops.wm.open_mainfile(filepath=str(seq),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1)
mapping=dict(np.load(X/'mapping.npz'))
legacy=dict(np.load(D/'baseline/mapping.npz'))
objects={n:s.objects[n]for n in sorted(mapping)}
details=[];rms=[];world=[]
M=np.load(X/'skin.npy')
oldids=[];newids=[];regions=[];wid=np.array([i for i in range(len(web.pos))])
for n,g in objects.items():
 src=legacy[n];dst=mapping[n]
 shared,a,b=np.intersect1d(src,dst,return_indices=True)
 oldids.append(a+old.meta['objs'][n][0]);newids.append(b+web.meta['objs'][n][0])
 regions.append((n,len(a)))
oldids=np.concatenate(oldids);newids=np.concatenate(newids)
record['pairedUnique']=len(oldids)
Fset={701,719,736,750,758,784,813,844,883,915,928,1000,1057,1058,1065,1082,1192,1276}
import subprocess
node=subprocess.Popen(['node',str(D/'evaluate.mjs')],stdout=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
def readarray(n):
 b=node.stdout.read(n*4)
 assert len(b)==n*4
 return np.frombuffer(b,dtype='<f4')
def js_sample():
 m=readarray(156*16).reshape(156,4,4).transpose(0,2,1)
 delta=readarray(len(web.pos)*3).reshape(-1,3)
 out=np.zeros_like(delta)
 pt=np.c_[web.pos+delta,np.ones(len(delta),'f')]
 for slot in range(4):
  b=web.index[:,slot];w=web.weights[:,slot]
  mask=w>0
  out[mask]+=w[mask,None]*np.einsum('nij,nj->ni',m[b[mask],:3],pt[mask])
 return out
cross=[]
for f in range(701,1277):
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 pred=js_sample()
 if f in Fset:
  independent=web.evaluate(f) if 719<=f<=883 else full.evaluate(f)
  cross.append(float(np.max(np.linalg.norm(pred-independent,axis=1))*1000))
 true=np.empty_like(pred)
 for n,g in objects.items():
  ev=g.evaluated_get(dg);vv=ev.data.vertices
  pos=np.empty((len(vv),3),'f');vv.foreach_get('co',pos.ravel())
  k,l=web.meta['objs'][n]
  true[k:k+l]=pos[mapping[n]]
 diff=np.linalg.norm(pred-true,axis=1)*1000
 if f in Fset:
  gap=None
  if 719<=f<=883:gap=np.linalg.norm(pred[newids]-old.evaluate(f)[oldids],axis=1)*1000
  n0=0
  for n,total in regions:
   k,l=web.meta['objs'][n]
   d=diff[k:k+l]
   earlier=gap[n0:n0+total]if gap is not None else None
   details.append([f,n,l,float(np.sqrt((d*d).mean())),float(d.max()),total,float(np.sqrt(np.mean(earlier*earlier))) if earlier is not None else '',float(earlier.max()) if earlier is not None else ''])
   n0+=total
  world.append(dict(frame=f,rms=float(np.sqrt((diff**2).mean())),peak=float(diff.max()),worst=next(n for n,(a,c)in web.meta['objs'].items()if a<=np.argmax(diff)<a+c),paired_peak=float(gap.max()) if gap is not None else None))
  print(f,world[-1],flush=True)
 rms.append([f,float(np.sqrt((diff*diff).mean())),float(diff.max()),int(diff.argmax())])
assert np.isfinite(rms).all() and node.wait(timeout=20)==0
record['jsReference']='JS AnimationController.raw/poseMatrices/deform + CPU skinning'
record['independentCalculationMM']=max(cross)
record.update(samples=len(rms)*len(web.pos),RMS=float(np.sqrt(np.mean(np.array(rms)[:,1]**2))),peak=max(r[2]for r in rms),worst=max(rms,key=lambda t:t[2]),examples=world)
for name,head,rows in [('metrics.csv',['sourceFrame','RMS_mm','max_mm','global_index'],rms),('parts.csv',['sourceFrame','mesh','split_n','RMS_mm','max_mm','common_n','V41_V42_RMS_mm','V41_V42_max_mm'],details)]:
 with (D/name).open('w',encoding='utf-8-sig',newline='')as file:
  w=csv.writer(file);w.writerow(head);w.writerows(rows)
(D/'validation.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
print('final',record['RMS'],record['worst'],flush=True)
assert record['peak']<.25

