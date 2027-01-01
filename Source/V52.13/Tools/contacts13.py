"""V52.13 • static contact audit. Blender -- Temp/trial.blend (relative to V52.13).
All counts refer to pairs of evaluated triangles, not penetration depths or visibility.
"""
from pathlib import Path
import bpy,sys,numpy as np,json,itertools,hashlib
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1]
path=R/sys.argv[sys.argv.index('--')+1]
sha=hashlib.sha256(path.read_bytes()).hexdigest()
B=bpy.data;C=bpy.context
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
scenes={s['trial']:s for s in B.scenes}
assert sorted(scenes)==['T1','U1']
frames=[0,1,13,25,37,85,120,130,140,150,160]
def objects(sc):
 return {o.get('id524',o.get('id523','')):o for o in sc.objects if o.type=='MESH'}
ids=sorted(objects(scenes['T1']))
assert len(ids)==126
metal=['Metal','Seat','Pin']
ribbon=['0948','0949','0950']
body=['0972']
lap=['0937','0940','0943','0974']
sleeve=['0938','0939']
cuff=['0935','0936','0941','0942']
badge=['0954','0958','0000']
trim=['0955','0956']
outfit=sleeve+cuff+badge+trim
hem=['Cascade','Middle','Turn']
leg=['0959','0960','0961','0962','0963','0964']
head=['0538','0539','0010','0009']
cloth=lap+['Dress']+hem+['0973']
pairs={}
def add(section,g,h):
 for a,b in itertools.product(g,h):
  key=tuple(sorted((a,b)))
  if key in pairs:continue
  if a in metal and b in metal:continue
  pairs[key]=section
add('pin_ribbon',metal+ribbon,ids)
add('skin_dress',body,['Dress'])
add('skin_blue',body,lap)
add('skin_arm',body,outfit)
add('skin_hem',body,hem+['0973'])
add('skin_self',body,body)
add('shoulder_badge',badge,lap+sleeve+cuff+['Dress']+head)
add('arm_garment',outfit,cloth+head)
add('cuff_trim',trim,outfit)
add('sleeve_cuff',sleeve+cuff,sleeve+cuff)
add('dress_layers',['Dress'],lap+hem+['0973'])
add('skirt_layers',hem,hem+lap+['0973'])
add('coat_layers',lap,lap+['0973'])
add('skirt_skin_legs',leg,cloth+outfit)
add('shoes_socks',leg,body+leg)
add('dress_self',['Dress'],['Dress'])
add('head',head,body+cloth)
add('waist_metal',['0952','0953'],body+cloth+outfit)
add('back_feather',['0612','0635','0658','0681','0704','0729','0752','0775','0798','0821'],body+cloth+outfit)
def meshes(sc,frame):
 if C.window.scene!=sc:C.window.scene=sc
 sc.frame_set(frame);C.view_layer.update();dg=C.evaluated_depsgraph_get()
 result={}
 for key,o in objects(sc).items():
  e=o.evaluated_get(dg);w=np.array(e.matrix_world);m=e.data
  m.calc_loop_triangles()
  v=np.empty((len(m.vertices),3),'f');t=np.empty((len(m.loop_triangles),3),'i')
  m.vertices.foreach_get('co',v.ravel());m.loop_triangles.foreach_get('vertices',t.ravel())
  p=v@w[:3,:3].T+w[:3,3]
  result[key]=(p,t,p.min(0),p.max(0))
 return result
def inspect(scene,frame):
 mi=meshes(scene,frame)
 cache={};hits={};summary={};samples={};ignored={};active=0
 def tree(n):
  if n not in cache:
   p,t,_,_=mi[n]
   cache[n]=BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)
  return cache[n]
 for (a,b),section in pairs.items():
  p,f,lo,hi=mi[a];q,g,ll,hh=mi[b]
  if (hi<ll).any() or (lo>hh).any():continue
  active+=1
  raw=tree(a).overlap(tree(b))
  if not raw:continue
  j=np.asarray(raw,dtype='i')
  if a==b:
   j=j[j[:,0]<j[:,1]]
   u,v=f[j[:,0]],g[j[:,1]]
   j=j[~(u[:,:,None]==v[:,None,:]).any((1,2))]
  if not len(j):continue
  u=p[f[j[:,0]]];v=q[g[j[:,1]]]
  d=u[:,:,None,:]-v[:,None,:,:]
  different=(d*d).sum(3).min((1,2))>4e-12
  tag=a+'/'+b
  if not different.all():ignored[tag]=int((~different).sum())
  if not different.any():continue
  z=j[different];u=u[different];v=v[different]
  interlo=np.maximum(u.min(1),v.min(1))*1000
  interhi=np.minimum(u.max(1),v.max(1))*1000
  mid=(interlo+interhi)*.5
  hits[tag]=len(z)
  summary[section]=summary.get(section,0)+len(z)
  idx=np.unique([mid[:,0].argmin(),mid[:,0].argmax(),mid[:,2].argmin(),mid[:,2].argmax(),0])
  samples[tag]=dict(lo=interlo.min(0).astype(float).round(2).tolist(),hi=interhi.max(0).astype(float).round(2).tolist(),examples=[[int(z[i,0]),int(z[i,1]),*mid[i].astype(float).round(2).tolist()]for i in idx])
 return dict(hits=hits,by_group=summary,samples=samples,ignored_vertex_seams=ignored,active=active)
out=dict(source=path.relative_to(R).as_posix(),sha256=sha,blender=bpy.app.version_string,frames=frames,mesh_count=len(ids),pair_count=len(pairs),pairs={'/'.join(k):v for k,v in pairs.items()},notes='BVH overlap on evaluated triangles; shared vertices and coincident vertex seams within 0.002 mm discarded. XYZ world mm bounding boxes and triangle pair IDs + overlap-box centres, not penetration depths. Includes original cuff, trim, metal insert and shoe assembly contacts. Brooch/seat/tongue internal assembly excluded. Static sample only.',scenes={k:{}for k in sorted(scenes)})
for f in frames:
 for k,doc in out['scenes'].items():
  a=doc[str(f)]=inspect(scenes[k],f)
  print(k,f,a['hits'] if f in (0,1) else a['by_group'],flush=True)
out['natural']=inspect(scenes['U1'],171)
assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
(R/'Audit/contacts.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
