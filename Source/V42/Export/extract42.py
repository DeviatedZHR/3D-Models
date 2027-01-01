"""blender -b --factory-startup --disable-autoexec -P extract42.py -- [test]"""
from pathlib import Path
import bpy,numpy as np,sys,csv,json,hashlib
D=Path(__file__).resolve().parent
A=D.parent/'Site/assets'
X=D/'intermediate'
S=D.parent.parent/'V41/Project/Assets/Keystone/Source'
if not S.is_dir():S=D/'baseline'
X.mkdir(parents=True,exist_ok=True)
A.mkdir(parents=True,exist_ok=True)
T='test' in sys.argv
src=next(D.parents[1].glob('*-V40-游戏运行版.blend')) if T else next(D.parent.glob('*-V42-游戏运行版.blend'))
def jsonsave(n,data):(X/n).write_text(json.dumps(data,ensure_ascii=False),'utf8')
def attr(c,k,num,typ='f'):
 a=np.empty((len(c),num),typ);c.foreach_get(k,a.ravel());return a
def norm(v):return v/np.maximum(1e-15,np.linalg.norm(v,axis=1,keepdims=True))
standard=json.loads((A/'legacy.json').read_text('utf8'))
materials=list(csv.DictReader((S/'Materials.csv').read_text('utf-8-sig').splitlines()))
slot={m['source']:m['slot']for m in materials}
print(src,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);r=s.objects['Keystone'];dg=bpy.context.evaluated_depsgraph_get()
names=[b['name']for b in standard['rig']];bones=[r.data.bones[i]for i in names]
bind=np.array([np.asarray(r.matrix_world@b.matrix_local)for b in bones])
rig=[dict(name=b.name,parent=names.index(b.parent.name)if b.parent else -1,pivot=bind[i,:3,3].tolist())for i,b in enumerate(bones)]
assert len(bones)==156 and all(a['parent']==b['parent']for a,b in zip(rig,standard['rig']))
assert all(i>b['parent']for i,b in enumerate(rig))
parts=[];groups={};objs={};maps={};shape={};n=0;details={};mapping={};objects=[];holders=[]
for o in sorted(s.objects,key=lambda o:o.name):
 if o.type!='MESH' or not o.name.startswith('Game_'):continue
 objects.append(o)
 m=o.data
 assert len(o.modifiers)==1 and o.modifiers[0].type=='ARMATURE'and o.modifiers[0].object==r
 assert np.max(abs(np.array(o.matrix_world)-np.eye(4)))<1.e-5
 pos=attr(m.vertices,'co',3)
 names0=[names.index(q.name)if q.name in names else -1 for q in o.vertex_groups]
 wt=np.zeros((len(pos),4),'f');ids=np.zeros((len(pos),4),'u1')
 for i,v in enumerate(m.vertices):
  g=sorted(((q.weight,names0[q.group])for q in v.groups if q.weight>0 and names0[q.group]>=0),reverse=True)
  assert 0<len(g)<=4
  for j,(w,b) in enumerate(g):wt[i,j]=w;ids[i,j]=b
 assert np.max(abs(wt.sum(1)-1))<.002
 wt/=wt.sum(1,keepdims=True)
 m.calc_loop_triangles();lt=m.loop_triangles
 ii=attr(lt,'loops',3,'i');mi=attr(lt,'material_index',1,'i').ravel()
 vid=attr(m.loops,'vertex_index',1,'i').ravel()
 uv=[attr(q.data,'uv',2)for q in m.uv_layers]
 if uv and m.uv_layers.active_index:uv[0],uv[1]=uv[1],uv[0]
 assert len(uv)<=2
 uv0=uv[0] if uv else np.zeros((len(vid),2),'f')
 uv1=uv[1] if len(uv)>1 else np.zeros_like(uv0)
 col=np.ones((len(vid),4),'f')
 for j,c in enumerate(m.color_attributes):
  a=attr(c.data,'color',4)
  if j>0:assert np.all(a==1);continue
  col=a[vid] if c.domain=='POINT' else a
 no=norm(attr(m.corner_normals,'vector',3));nbad=(np.linalg.norm(no,axis=1)<.5)
 no[nbad]=attr(m.vertices,'normal',3)[vid[nbad]]
 no[np.linalg.norm(no,axis=1)<.5]=[0,0,1]
 no=norm(no)
 # Split by all active corner attributes. Retain tangent handedness across mirrored UV islands.
 tt0,tt1=(uv0[ii[:,j]]-uv0[ii[:,0]] for j in [1,2])
 det=tt0[:,0]*tt1[:,1]-tt1[:,0]*tt0[:,1]
 sgn=np.ones((len(vid),1),'f');sgn[ii[det<-1e-12]]=-1
 keys=np.c_[vid, np.rint(no*127), uv0,uv1,col,sgn]
 _,first,inv=np.unique(keys,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
 ix=vid[first];cnt=len(ix)
 objs[o.name]=[n,cnt];maps[o.name]=ix
 parts.append(np.c_[pos[ix],no[first],uv0[first],ids[ix],wt[ix],uv1[first],col[first],sgn[first]])
 details[o.name]=dict(src=len(m.vertices),split=cnt,zeroNormals=int(nbad.sum()),uvs=[a.name for a in m.uv_layers],color=[a.name for a in m.color_attributes],start=n,triangles=len(lt))
 for k in np.unique(mi):
  name=m.materials[int(k)].name
  key=slot.get(name,name)
  assert key in [q['slot']for q in materials],(o.name,key)
  groups.setdefault(key,[]).append(inv[ii[mi==k]]+n)
 if m.shape_keys:
  blocks=m.shape_keys.key_blocks
  assert all(abs(k.value)<1.e-5 for k in list(blocks)[1:]),o.name
  for k in list(blocks)[1:]:
   assert k.relative_key==blocks[0],k.name
   d=attr(k.data,'co',3)[ix]-pos[ix]
   nz=np.flatnonzero(np.max(np.abs(d),axis=1)>5.5e-7)
   sk=o.name+'_'+k.name
   shape[sk]=np.c_[n+nz,d[nz]].astype('f')
   holders.append((sk,k))
 n+=cnt
parts=np.concatenate(parts).astype('f');groups={k:np.concatenate(a).astype('i') for k,a in groups.items()}
print('geometry',parts.shape,len(groups),len(objs),len(shape),sum(len(a)for a in groups.values()),flush=True)
assert len(shape)==404 and len(groups)==64 and len(objs)==131
np.savez(X/'vertices.npz',v=parts,bind=bind,**groups)
np.savez(X/'shapes.npz',**shape);np.savez(X/'mapping.npz',**maps)
jsonsave('skeleton.json',dict(rig=rig,objs=objs,objects=details,filename=src.name,digest=hashlib.sha256(src.read_bytes()).hexdigest()))
mats=[];coeff=[];invbind=np.linalg.inv(bind)
fs=[1,701,719,736,750,758,784,813,844,883,915,928,1000,1057,1058,1065,1082,1192,1276]
for f in range(701,1277):
 s.frame_set(f)
 dg=bpy.context.evaluated_depsgraph_get()
 arm=r.evaluated_get(dg)
 world=np.asarray(arm.matrix_world)@np.array([np.asarray(arm.pose.bones[b].matrix)for b in names])
 mats.append(world@invbind)
 coeff.append([k.value for _,k in holders])
 if f in fs:
  targets=[]
  for o in objects:
   e=o.evaluated_get(dg)
   x=attr(e.data.vertices,'co',3)[maps[o.name]]
   targets.append(x)
  np.save(X/f'check{f}.npy',np.concatenate(targets))
  print(f,'frame',flush=True)
np.save(X/'skin.npy',np.array(mats))
np.savez(X/'coeff.npz',**{k:x for (k,_),x in zip(holders,np.array(coeff,'f').T)})
print('done',flush=True)

