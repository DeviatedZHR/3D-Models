import bpy,numpy as np,sys,json,runpy,hashlib,collections,time
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
def load(n):return json.loads((v/(n+'.json')).read_text('utf8'))
def save(n,d):(v/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def sel(n):return next(k for k in names if k.startswith(n))
def digest(s):
 h=lambda b:hashlib.sha256(b).hexdigest()
 d={}
 for o in s.objects:
  if not o.name.startswith('31 · '):continue
  m=o.data;a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
  cols=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',cols)
  tex=[]
  for t in m.uv_layers:
   l=np.empty((len(m.loops),2),'f');t.data.foreach_get('uv',l.ravel());tex.append(h(l.tobytes()))
  d[o.name]=[len(m.vertices),len(m.polygons),h(a.tobytes()),tex,h(cols.tobytes()),[t.name for t in m.materials]]
 return dict(pieces=d,images={i.name:h(i.packed_file.data)for i in bpy.data.images if i.packed_file},source={t.name:h(t.as_string().encode('utf8'))for t in bpy.data.texts if t.name.startswith('31W')})
def read(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;bpy.context.view_layer.update();return s
if not (v/'source_signature.json').exists():save('source_signature',digest(read(v.parent/'v35/master.blend')))
s=read(v/(tag+'.blend'));assert s.frame_current==1
D=digest(s);save(tag+'_signature',D)
orig=load('source_signature');print('SIGNATURE',[(n,orig[n]==D[n],len(D[n])) for n in orig],flush=True)
O=s.objects;R=O['RIG_FEMEND']
runpy.run_path(str(v/'audit.py'))['audit'](s,tag)
V=load(tag+'_objs');B=load(tag+'_bones');oldB=load('v35_bones')
ref=np.load(v/'start.npz');names=list(ref.files);targ=np.load(v/'target.npz')
def points(n):
 ev=O[n].evaluated_get(dg);x=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',x.ravel())
 W=np.array(ev.matrix_world);return (x@W[:3,:3].T+W[:3,3])*1000.
def stat(p):
 d=np.linalg.norm(p,axis=1);return [float(np.mean(d)),float(np.percentile(d,95)),float(d.max()),int(d.argmax())]
def frame(f):
 global dg
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
frame(1)
start={k:points(k)for k in names}
summary={}
summary['rest']={arm:[len(oldB[arm]),len(B[arm]),max(np.abs(np.array(b['rest'])-B[arm][n]['rest']).max() for n,b in oldB[arm].items())]for arm in oldB}
summary['checksums']={k:D[k]==orig[k]for k in D}
weak=collections.Counter()
for block in bpy.data.user_map():
 w=getattr(block,'library_weak_reference',None)
 if w:weak[w.filepath]+=1
summary['external']=list(collections.Counter(bpy.utils.blend_paths(absolute=False,packed=False))-weak)
summary['weak_metadata']=sum(weak.values());summary['linked_libraries']=len(bpy.data.libraries);summary['auto_scripts']=len([t for t in bpy.data.texts if t.use_module])
bpy.ops.file.report_missing_files()
summary['compare']={n:stat(start[n]-ref[n])for n in names}
summary['bind']={n:stat(start[n]-targ[n])for n in targ.files}
summary['pmx']=dict(count=len(D['pieces']),enabled=sum(1 for n in D['pieces'] if any(m.type=='ARMATURE' and m.show_render and m.show_viewport and m.object==R for m in O[n].modifiers)))
summary['no_link']=[n for n,d in V.items()if d['render']and not d['parent']and not any(m[0]=='ARMATURE' and m[3]and m[4]for m in d['mods'])]
summary['meshOK']=all(V[n]['render']for n in names)
summary['normalized']={n:max(abs(1.-sum(g.weight for g in i.groups))for i in O[n].data.vertices)for n in targ.files}
summary['finger_influence']=[n for n in targ.files if any('Finger' in g.name for g in O[n].vertex_groups)]
summary['unexpected']=sorted([(round(e[2],6),n)for n,e in summary['compare'].items() if not n.startswith(('31 · 立领','31 · 挂领刺绣','肩颈 · 挂领'))],reverse=True)[:8]
print('at rest',summary['unexpected'][:4],summary['no_link'],summary['external'][:3],flush=True)
print('BONES',summary['rest'],flush=True)
motion=load('motion');frames=motion['frames']
def dist_all(n,p,edges):
 d=np.linalg.norm((p[edges[:,0]]-p[edges[:,1]]),axis=1)
 return d
E={};EL={};rigid=[n for n in targ.files if any(c in n for c in ['袖箍','吊扣','胸针','皮鞋','袜侧','肩扣','阔口'])]
for n in targ.files:
 a=np.empty((len(O[n].data.edges),2),'i');O[n].data.edges.foreach_get('vertices',a.ravel());E[n]=a;EL[n]=dist_all(n,start[n],a)
joins=load('seams');seam=sel('35 · 肩缝')
links=[x for x in joins if x[3]<.05]
summary['seam_matched']=len(links)
print('matched',len(links),flush=True)
save(tag+'_qa',summary)
configs=['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','肩颈 · 挂领','31 · 立领','31 · 挂领刺绣','31 · 肩部翻领','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 白色内袖.L','31 · 白色内袖.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','35 · 肩缝']
cn=[sel(n)for n in configs]; pairs=[(0,2),(0,3),(0,4),(0,5),(0,6),(1,6),(7,8),(7,9),(7,10),(7,11),(7,12),(17,13),(18,14),(17,15),(18,16),(7,4),(7,19)]
edges={};sample={};hits={};body={};b0={}
for i,n in enumerate(cn):
 ev=O[n].evaluated_get(dg);tr=ev.data.loop_triangles;ids=np.empty((len(tr),3),'i');tr.foreach_get('vertices',ids.ravel());edges[n]=ids.tolist()
watch=list(dict.fromkeys(targ.files+cn[:17]+[sel('银发 · 11 主体'),sel('S_actor_endminf_face')]))
def hm(n):
 pb=R.pose.bones[n];return np.array(R.matrix_world@pb.matrix)
def pose(f):
 return {n:hm(n)for n in ['DEF-Head','DEF-Chest','DEF-Spine']+['DEF-'+n+'.'+lr for n in ['Finger_Thumb1','Wrist','Forearm_2','UpperArm_1','Thigh_1','Knee_1','Foot'] for lr in 'LR']}
if tag in ('master','candidate')and not 'quick'in args:seq=list(range(1,386))
else:seq=sorted(set(frames.values())|set(range(1,386,12)))
for f in seq:
 frame(f);p={n:points(n) for n in watch};M=pose(f)
 if f==1:b0=M
 if f==161:initial=p;th0=M
 if f==169:
  summary['thumb']={n:stat(p[n]-initial[n])for n in targ.files}
  summary['thumb_deg']={n:float(np.degrees(Matrix(th0[n]).to_quaternion().rotation_difference(Matrix(M[n]).to_quaternion()).angle)) for n in M if 'Thumb' in n}
 if f==385:
  summary['return']={n:stat(points(n)-start[n])for n in names}
  summary['bone_return']=float(max(abs(M[n]-b0[n]).max()for n in M))
 data={};sn={};mx=0.
 for n in E:
  ok=EL[n]>.5
  if not np.any(ok):continue
  q=dist_all(n,p[n],E[n])[ok]/EL[n][ok]
  z=max(abs(q.min()-1),abs(q.max()-1))
  if n in rigid:mx=max(mx,z)
  if f in frames.values():sn[n]=[float(q.min()),float(q.max())]
 if sn:sample[f]=sn
 data['rigid_max']=float(mx);data['seam_max_mm']=max([float(np.linalg.norm(p[seam][i]-p[n][k]))for i,n,k,d in links]or[0.])
 data['joints_mm']={n:(m[:3,3]*1000).round(3).tolist() for n,m in M.items()}
 body[f]=data
 if tag in ('master','candidate') or f in frames.values()or f in [14,39,68,99,116,131,155,165,180,207,233,251,267,282,303,319,337,341,349,355,361,373,377,381] or f%8==1:
  trees={}
  for i,n in enumerate(cn):
   if n not in p:p[n]=points(n)
   tr=O[n].evaluated_get(dg).data.loop_triangles;ids=np.empty((len(tr),3),'i');tr.foreach_get('vertices',ids.ravel());edges[n]=ids.tolist()
   trees[i]=BVHTree.FromPolygons(p[n].tolist(),edges[n],all_triangles=True)
  hits[f]={configs[i]+' / '+configs[j]:len(trees[i].overlap(trees[j]))for i,j in pairs}
 if f%48==1:print('QA',f,flush=True)
summary['seam_max_mm']=max(a['seam_max_mm']for a in body.values())
summary['rigid_max']=max(a['rigid_max']for a in body.values())
summary['samples']=len(body);summary['hit_samples']=len(hits)
summary['contacts']={k:[max(a[k]for a in hits.values()),[f for f in hits if hits[f][k]]]for k in hits[1]}
for k in ('thumb','return'):print(k,max(a[2]for a in summary[k].values()),flush=True)
for n,(q,F)in summary['contacts'].items():print(n,q,len(F),F[:5])
save(tag+'_qa',summary);save(tag+'_bvh',hits);save(tag+'_edges',sample);save(tag+'_path',body)
print('DONE',tag,flush=True)