"""Generate game-model world-space fixtures from V40 release. Blender 5.3 --background --disable-autoexec."""
import bpy, numpy as np,struct,gzip,csv,hashlib,time,json,io,zipfile,sys,os
from pathlib import Path
p=Path(__file__).resolve().parent
r=p.parents[2]; dst=p.parents[1]/'Project/Assets/Keystone/Truth/Editor'
dst.mkdir(parents=True,exist_ok=True)
assert (r/'V41').resolve()==p.parents[1]
base=next(r.glob('*-V40-游戏运行版.blend')); package=next(r.glob('*-V40-Unity导出包.zip'))
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
def readcsv(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def save(f,data):f.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
with zipfile.ZipFile(package)as z:
 bones=readcsv(z.read('Keystone/Skeleton.csv'))
 matrices=json.loads(z.read('Keystone/BindMatrices.json').decode())
 geom=readcsv(z.read('Keystone/Geometry.csv'))
 shapes=readcsv(z.read('Keystone/Shapes.csv'))
 fbx=hashlib.sha256(z.read('Keystone/Full.fbx')).hexdigest()
 curves=json.loads(z.read('Keystone/MorphCurves.json'))['tracks']
names=[b['joint']for b in bones];N=len(names)
assert N==156 and names[0]=='Root'
assert set(names)-set(matrices['bones'])=={'Root'}
bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);rig=s.objects['Keystone']
dag=bpy.context.evaluated_depsgraph_get()
assert len(rig.data.bones)==N and s.render.fps/s.render.fps_base==24
bind=np.array([np.array(rig.matrix_world@rig.data.bones[n].matrix_local)for n in names])
assert np.max(np.abs(bind[0]-np.eye(4)))<1e-6
rest=matrices['bones']
err=float(np.max(np.abs(np.array([rest[n]for n in names[1:]])-bind[1:])))
print('bind coefficient err',err,flush=True)
assert err<.001
assert max(np.linalg.norm(np.array([float(b['bind_'+c+'_m'])for c in 'XYZ'])-B[:3,3])for b,B in zip(bones,bind))<1.e-6
assert all((rig.data.bones[n].parent.name if rig.data.bones[n].parent else '')==b['parent']for n,b in zip(names,bones))
save(p/'BindMatrices156.json',{**matrices,'note':'Root verified against V40 runtime rest. XYZ metres, Blender Z-up. Additional checks in summary.json.','bones':{'Root':bind[0].tolist(),**rest}})
groups={};rng=np.random.default_rng(41);objs=[]
for part in sorted(geom,key=lambda x:x['Game']):
 n=part['Game'];o=s.objects[n];count=int(part['vertices']);nv=len(o.data.vertices)
 assert nv==count and len(o.evaluated_get(dag).data.vertices)==nv
 assert np.max(abs(np.array(o.matrix_world)-np.eye(4)))<1.e-5
 assert len(o.modifiers)==1 and o.modifiers[0].type=='ARMATURE'and o.modifiers[0].object==rig
 groups[n]=[v['channel']for v in shapes if v['renderer']==n]
 if groups[n]:
  assert groups[n]==[k.name for k in o.data.shape_keys.key_blocks][1:]
  assert max(abs(k.value)for k in list(o.data.shape_keys.key_blocks)[1:])<.00001
 objs.append(o)
assert len(objs)==131 and sum(map(len,groups.values()))==404
def vertices(o):
 e=o.evaluated_get(dag);m=e.data;w=np.array(e.matrix_world,'f')
 v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
 return v@w[:3,:3].T+w[:3,3]
def pose():
 return np.array([(rig.matrix_world@rig.pose.bones[n].matrix).translation[:]for n in names],dtype='<f4')
def put(i):h.write(struct.pack('<i',i))
def string(u):
 b=u.encode('utf-8');put(len(b));h.write(b)
def row(v):h.write(np.ascontiguousarray(v,dtype='<f4').tobytes())
def shapeValues(o):
 if not groups[o.name]:return np.empty(0,'f')
 return np.array([k.value for k in list(o.data.shape_keys.key_blocks)[1:]],'f')*100
checked=[];tot=pts=0;pick=[];restX=[];stats={}
dense={1,701,736,750,758,915,928,1000,1057,1058,1065,1082,1192,1276,1344}
hits={(736,'Fit_0938_01'):-100.,(758,'Fit_0538_01'):-98.693,(1057,'Fit_0946_00'):-100.,(1058,'Fit_0538_00'):-100.}
path=dst/'V40Truth.bytes'; start=time.monotonic()
curr=0;larger=0.;peak=0.
with gzip.GzipFile(filename=str(path),mode='wb',compresslevel=3,mtime=0)as h:
 h.write(b'KST41W02')
 put(N)
 for i,(n,b)in enumerate(zip(names,bones)):
  string(n);string(b['parent']);row(bind[i,:3,3])
 put(len(objs))
 for o in objs:
  n=o.name;m=o.data;x=vertices(o);restX.append(x);nv=len(x)
  selected=set(np.concatenate([x.argmin(0),x.argmax(0)]))
  if groups[n]:
   for k in list(m.shape_keys.key_blocks)[1:]:
    a=np.empty_like(x);k.data.foreach_get('co',a.ravel())
    selected.add(np.argmax(np.sum((x-a)**2,axis=1)))
  pool=np.setdiff1d(np.arange(nv),np.array(list(selected)))
  count=min(nv,max(len(selected),12+int(nv*.085)))
  selected=np.sort(np.concatenate([np.array(list(selected)),rng.choice(pool,count-len(selected),replace=False)])).astype('<i4')
  pick.append(selected);tot+=nv;pts+=len(selected)
  string(n);put(nv);put(len(selected));h.write(selected.tobytes());row(x)
  uv=m.uv_layers.active
  us=[set()for k in x]
  if uv:
   for l,d in zip(m.loops,uv.data):us[l.vertex_index].add(tuple(d.uv))
  wts=[[ (names.index(o.vertex_groups[g.group].name),float(g.weight)) for g in v.groups if g.weight>1e-7]for v in m.vertices]
  dupe={}
  for i,(v,ts,ww)in enumerate(zip(x,us,wts)):
   put(len(ts))
   for u in sorted(ts):row(u)
   put(len(ww))
   for j,w in ww:put(j);row(w)
   a=tuple(np.round(v,6));dupe[a]=dupe.get(a,0)+1
  put(len(groups[n]))
  for k in groups[n]:string(k)
  stats[n]=dict(vertices=nv,samples=count,duplicates=nv-len(dupe),uv=sum(bool(ts)for ts in us),maxWeights=max(map(len,wts)))
 print('counts',tot,pts,'objects',len(objs),flush=True)
 frames=[1,*range(701,1277),1344]
 put(len(frames))
 roots=[];xy=[];neg=0
 for f in frames:
  s.frame_set(f);P=pose();pivot=P[0];full=f in dense
  put(f);put(int(full));row(P);bounds=[]
  roots.append(pivot.copy())
  for j,o in enumerate(objs):
   X=vertices(o);V=shapeValues(o);assert np.isfinite(X).all()and np.isfinite(V).all()
   if full:row(X)
   else:
    y=X[pick[j]]-pivot
    R=np.rint(y*16384)
    assert np.max(abs(R))<=32767
    peak=max(peak,float(np.max(np.linalg.norm(y-R/16384,axis=1))))
    h.write(R.astype('<i2').tobytes())
   row(V)
   if full:
    for n,v in zip(groups[o.name],V):
     if (f,n)in hits:
      assert abs(hits[f,n]-v)<.002
      checked.append([f,o.name,n,float(v)])
   if 701<=f<=1276:neg+=sum(float(v)<-.001 for v in V)
   if o.name in ('Game_0962','Game_0964'):bounds.append(float(X[:,2].min()))
  xy.append([f,*map(float,pivot),*bounds])
  if f%100==0:print('sampled',f,round(time.monotonic()-start,2),flush=True)
assert len(checked)==4
with (p/'RootShoes.csv').open('w',newline='')as fp:
 w=csv.writer(fp);w.writerow(['frame','root_X','root_Y','root_Z','soleL_z','soleR_z']);w.writerows(xy)
allX=np.vstack(restX);root={a[0]:np.array(a[1:4])for a in xy}
destats=dict(source=base.name,sourceSha=digest(base),FullFBX=fbx,outputs=path.name,sha=digest(path),size=path.stat().st_size,Blender=bpy.app.version_string,scene=s.name,bones=N,SkeletonCsv=len(bones),rawMatrices=len(rest),rootMissingFromOriginalMatrices=True,root=bind[0].tolist(),bindCoefficientMaxError=err,meshCount=len(objs),vertexCount=tot,sparse=pts,perFrame='dense on specified frames, otherwise sparse',fullFrames=sorted(dense),frameCount=len(frames),mainSamples=(len(dense)-2)*tot+(576-len(dense)+2)*pts,maxQuantizedMM=peak*1000,boundsMetres=[allX.min(0).tolist(),allX.max(0).tolist()],spanMetres=np.ptp(allX,axis=0).tolist(),netMetres={f'{a}-{b}':float(np.linalg.norm(root[b][:2]-root[a][:2]))for a,b in [(701,1276),(1092,1246)]},shapeCount=sum(map(len,groups.values())),fitted=sum(n.startswith('Fit_')for t in groups.values()for n in t),negativeSamples=neg,checks=checked,objects=stats)
print({k:v for k,v in destats.items()if k not in ('objects','root')})
save(p/'summary.json',destats)

