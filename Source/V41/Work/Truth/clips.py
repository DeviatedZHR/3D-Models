"""V41 independent offline verification: cold imported Blender 5.3, no Unity results."""
import bpy,sys,time,csv,io,hashlib,json,struct,math
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;u=p.parents[1]/'Project/Assets/Keystone/Source';q=p/'Transient';q.mkdir(exist_ok=True)
T=time.monotonic()
def show(*a):print('VERIFY',round(time.monotonic()-T,2),*a,flush=True)
def sha(f):return hashlib.sha256((u/f).read_bytes()).hexdigest()
def save(n,x): (p/(n+'.json')).write_text(json.dumps(x,indent=1,ensure_ascii=False),'utf8')
table=json.loads((u/'MorphCurves.json').read_text('utf8'))
groups=list(csv.DictReader((u/'Geometry.csv').open(encoding='utf-8-sig')))
aShapes=list(csv.DictReader((u/'Shapes.csv').open(encoding='utf-8-sig')))
bones=list(csv.DictReader((u/'Skeleton.csv').open(encoding='utf-8-sig')))
spec=table['clips'];tracks=table['tracks']
assert len(spec)==8 and len(tracks)==378 and table['fps']==24
alltracks={(t['renderer'],t['key']):np.array(t['percent'])for t in tracks}
assert len(alltracks)==len(tracks)
names=[b['joint']for b in bones]
ids=sorted(int(g['Game'][5:])for g in groups)
count={int(a['Game'][5:]):int(a['vertices'])for a in groups}
shapes=[(int(r['renderer'][5:]),r['channel'])for r in aShapes];allkeys={i:[k for j,k in shapes if j==i]for i in ids}
total=sum(count.values());prefix=np.cumsum([0]+[count[i]for i in ids])
slices={i:slice(int(prefix[j]),int(prefix[j+1]))for j,i in enumerate(ids)}
keynames=[v for v in shapes if not v[1].startswith('Fit_')];facemask=[j for j,x in enumerate(shapes)if x in keynames]
holdInfo={}
def fresh():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.render.fps=24;s.render.fps_base=1
 return s
def importer(key):
 known=set(bpy.context.scene.objects)
 bpy.ops.import_scene.fbx(filepath=str(u/(key+'.fbx')),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 oo=set(bpy.context.scene.objects)-known
 rig,=[o for o in oo if o.type=='ARMATURE']
 assert set(names)=={b.name for b in rig.pose.bones}
 return rig,oo
def arrays(s,rig):
 objects={i:s.objects[f'Game_{i:04d}']for i in ids}
 for i,o in objects.items():
  assert len(o.data.vertices)==count[i],(o.name,len(o.data.vertices))
  assert any(m.type=='ARMATURE'and m.object==rig for m in o.modifiers)
 keys=[objects[i].data.shape_keys.key_blocks[n]for i,n in shapes]
 return objects,keys
def xyz(obj,dg):
 e=obj.evaluated_get(dg);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());w=np.asarray(e.matrix_world,dtype='f')
 return a@w[:3,:3].T+w[:3,3]
def cloud(objects,dg):
 return np.vstack([xyz(objects[i],dg)for i in ids])
def joint(rig,rest=False):
 if rest:return np.stack([np.array(rig.matrix_world@rig.data.bones[n].matrix_local)for n in names])
 return np.stack([np.array(rig.matrix_world@rig.pose.bones[n].matrix)for n in names])
def values(keys):return np.array([k.value*100 for k in keys])
def diffv(a,b):
 v=np.linalg.norm(a-b,axis=-1)*1000
 return [round(float(np.sqrt(np.mean(v*v))),7),round(float(v.max()),7)]
def fixed(x):return [float(x)for x in np.round(x,8)]
def triangles(objects):
 ts={}
 for i in (844,848,849,850,940,944,946):
  z=objects[i].data.loop_triangles;y=np.empty((len(z),3),'i');z.foreach_get('vertices',y.ravel());ts[i]=y
 return ts
def hands(X,B,tris):
 cache={}
 def tree(i):
  if i not in cache:cache[i]=BVHTree.FromPolygons(X[slices[i]].tolist(),tris[i].tolist(),all_triangles=True)
  return cache[i]
 def side(i,n):
  b=B[names.index('DEF-Wrist.'+n)];z=(X[slices[i]]-b[:3,3])@b[:3,0]
  hits=[[a for a,c in tree(i).overlap(tree(k))]for k in (940,944,946)]
  touch=int(sum((z[tris[i][v]].max(1)>.015).sum()for v in hits))
  legs=sum(len(tree(i).overlap(tree(t)))for t in (849,850))
  return [touch,int(legs)]
 return [side(848,'L'),side(844,'R')]
def ground(X,last):
 out=[]
 for i in (962,964):
  v=X[slices[i]];y=float(v[:,2].min()*1000);d=None;num=0
  if last is not None:
   u=last[slices[i]]
   on=(u[:,2]<.005)&(v[:,2]<.005)
   num=int(on.sum())
   if num>=4:
    delta=(v[on,:2]-u[on,:2])*1000
    d=round(float(np.median(np.linalg.norm(delta,axis=1))),5)
  out.append([round(y,5),num,d])
 return out
def state(X,B,V):
 root=B[0,:3,3]
 wrists=[B[names.index('DEF-Wrist.'+k),:3,3]-root for k in ('L','R')]
 return {'root':fixed(root),'wrists':[fixed(x)for x in wrists],'face':fixed(V[facemask]),'X':X.copy()}
def step(a,b):
 delta=(np.asarray(b['root'])-a['root'])*1000
 wa,wb=np.array(a['wrists']),np.array(b['wrists'])
 face=np.abs(np.asarray(a['face'])-b['face'])
 return {'rootStep_mm':fixed(delta),'horizontal_mm':round(float(np.linalg.norm(delta[:2])),5),'wristLocalStep_mm':fixed(np.linalg.norm(wa-wb,axis=1)*1000),'faceJump_pct':float(max(face)),'faceKey':keynames[int(face.argmax())][1],'cuffLocalPeak_mm':fixed([np.linalg.norm((b['X'][slices[k]]-a['X'][slices[k]])*1000-delta,axis=1).max()for k in (941,942)])}
def bakeShape(keys,start,end):
 N=end-start+1
 for key,(i,n)in zip(keys,shapes):
  k=(f'Game_{i:04d}',n)
  if start>1276 or k not in alltracks:continue
  seq=alltracks[k][start-701:end-700]/100.
  key.slider_min=-1.2 if n.startswith('Fit_')else 0;key.slider_max=1.2
  key.value=float(seq[0]);key.keyframe_insert('value',frame=start)
  a=key.id_data.animation_data
  fc=a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves.find(key.path_from_id('value'))
  points=fc.keyframe_points;points.add(N-1)
  xy=np.ascontiguousarray(np.c_[np.arange(start,end+1),seq],'f')
  points.foreach_set('co',xy.ravel());points.foreach_set('interpolation',np.full(N,bpy.types.Keyframe.bl_rna.properties['interpolation'].enum_items['LINEAR'].value,'i'));fc.update()
def base():
 s=fresh();rig,_=importer('Full');ob,keys=arrays(s,rig);dg=bpy.context.evaluated_depsgraph_get()
 X=np.lib.format.open_memmap(q/'full.npy','w+',dtype='f',shape=(576,total,3))
 K=np.zeros((576,len(shapes)),'f');B=np.zeros((576,len(names),4,4))
 for j in range(576):
  s.frame_set(j+701);X[j]=cloud(ob,dg);K[j]=values(keys);B[j]=joint(rig)
  if j%100==0:show('Full',j)
 X.flush();np.savez(q/'fullState.npz',K=K,B=B,bind=joint(rig,True))
if 'reuse'not in sys.argv:base()
ref=np.load(q/'full.npy',mmap_mode='r');refS=np.load(q/'fullState.npz');R,K=refS['B'],refS['K'];out={}
manifest={'blender':bpy.app.version_string,'note':'Actual Blender FBX import and Blender skinning, not a Unity test','source':{s:sha(s)for s in ['Full.fbx','Keystone.fbx','MorphCurves.json',*[a['name']+'.fbx'for a in spec]]},'geometry':len(groups),'vertices':total,'channels':len(shapes),'tracks':len(alltracks),'samples':{},'handoffs':{},'fullRootNetMetres':float(np.linalg.norm(R[-1,0,:2,3]-R[0,0,:2,3]))}
lastkey=None;past=None
for ci,take in enumerate(spec):
 label=take['name'];start=take['first'];end=take['last'];main=end<1301;N=end-start+1
 s=fresh();r,_=importer('Keystone');ob,keys=arrays(s,r);tri=triangles(ob)
 fingers=[]
 for ii in (848,844):
  obj=ob[ii];idx=[v.index for v in obj.data.vertices if sum(g.weight for g in v.groups if obj.vertex_groups[g.group].name.startswith('DEF-Finger_'))>=0.5]
  assert len(idx)>400
  fingers.append(np.asarray(idx)+slices[ii].start)
 source,_=importer(label)
 action=source.animation_data.action
 assert tuple(action.frame_range)==(start,end)
 a=r.animation_data_create();a.action=action;a.action_slot=source.animation_data.action_slot
 check=joint(source,True)-joint(r,True)
 bindErr=float(np.linalg.norm(check[:,:3,3],axis=1).max()*1000)
 assert np.max(np.abs(check))<1e-4
 dg=bpy.context.evaluated_depsgraph_get();raw=[];show(label,'bound',bindErr)
 if main:
  for f in range(start,end+1):
   s.frame_set(f);raw.append(diffv(cloud(ob,dg),ref[f-701]))
  bakeShape(keys,start,end);s.frame_set(start-1)
 metrics={};prior=None;sole=[];steps=[];firstState=None
 for f in range(start,end+1):
  s.frame_set(f);X=cloud(ob,dg);B=joint(r);V=values(keys)
  row={'root':fixed(B[0,:3,3]),'foot':ground(X,None if prior is None else prior['X']),'intersections':hands(X,B,tri),'facePeak_pct':float(abs(V[facemask]).max()),'negative':int((V<-.001).sum())}
  st=state(X,B,V)
  if firstState is None:firstState=st
  if prior is not None:steps.append(step(prior,st))
  if main:
   j=f-701;Y=ref[j];row.update({'raw':raw[f-start],'replay':diffv(X,Y),'boneMax_mm':diffv(B[:,:3,3],R[j,:,:3,3])[1],'coefficientPctPeak':float(abs(V-K[j]).max()),'facePctPeak':float(abs(V[facemask]-K[j,facemask]).max()),'rootDiff_mm':float(np.linalg.norm(B[0,:3,3]-R[j,0,:3,3])*1000),'handPeak_mm':[diffv(X[slices[i]],Y[slices[i]])[1]for i in (848,844)],'cuffPeak_mm':[diffv(X[slices[i]],Y[slices[i]])[1]for i in (941,942)],'solePeak_mm':[diffv(X[slices[i]],Y[slices[i]])[1]for i in (962,964)]})
   row['fingerPeak_mm']=[diffv(X[g],Y[g])[1]for g in fingers]
  if f==1344:np.save(q/('hold_'+label+'.npy'),X)
  if prior is not None:row['step']=steps[-1]
  metrics[f]=row;prior=st
 if main and past is not None:
  cut=step(past,firstState);cut['omittedFrames']=start-lastkey[1]-1
  through=[step(state(ref[k],R[k],K[k]),state(ref[k+1],R[k+1],K[k+1]))for k in range(lastkey[1]-701,start-701)]
  cut['sourceMaxRoot_mm']=max(d['horizontal_mm']for d in through)
  cut['sourceMaxFace_pct']=max(d['faceJump_pct']for d in through)
  cut['sourceMaxWrist_mm']=max(max(d['wristLocalStep_mm'])for d in through)
  cut['sourceMaxCuff_mm']=max(max(d['cuffLocalPeak_mm'])for d in through)
  manifest['handoffs'][lastkey[0]+'-'+label]=cut
 rows=list(metrics.values())
 rawstat=lambda what: [float(np.sqrt(np.mean(np.array([d[what][0]for d in rows])**2))),max(d[what][1]for d in rows)]
 summary=dict(frames=N,first=start,last=end,bindPeak_mm=bindErr,rootNetMetres=float(np.linalg.norm(np.array(prior['root'][:2])-firstState['root'][:2])),handsIntersectionFrames=[sum(d['intersections'][i][0]>0 for d in rows)for i in (0,1)],bodyIntersectionFrames=[sum(d['intersections'][i][1]>0 for d in rows)for i in (0,1)],minSole_mm=[min(d['foot'][i][0]for d in rows)for i in (0,1)],facePeak_pct=max(d['facePeak_pct']for d in rows),cuffMaxStep_mm=[max(d['cuffLocalPeak_mm'][i]for d in steps)for i in (0,1)])
 summary.update(dict(loopCut=step(prior,firstState),fingerVertexCounts=[len(i)for i in fingers],activeNegativeSamples=sum(d['negative']for d in rows),peakWristStep_mm=max(max(v['wristLocalStep_mm'])for v in steps),cuffMaxFrame=start+1+int(np.argmax([max(v['cuffLocalPeak_mm'])for v in steps]))))
 summary['stanceMotion']=[]
 for i in (0,1):
  counted=[r0['foot'][i][2]for r0 in rows if r0['foot'][i][2]is not None]
  summary['stanceMotion'].append([len(counted),float(np.median(counted)),float(np.percentile(counted,95)),max(counted)]if counted else [0,None,None,None])
 if main:
  summary['before']=rawstat('raw');summary['after']=rawstat('replay')
  for key in ('boneMax_mm','coefficientPctPeak','facePctPeak','rootDiff_mm'):summary[key]=max(d[key]for d in rows)
  for key in ('handPeak_mm','fingerPeak_mm','cuffPeak_mm','solePeak_mm'):summary[key]=[max(d[key][i]for d in rows)for i in (0,1)]
  past=prior;lastkey=(label,end)
 manifest['samples'][label]=summary
 save('samples_'+label,metrics);save('clips',manifest)
 show('FINISH',label,summary.get('before'),summary.get('after'),summary.get('rootNetMetres'))
show('DONE')

