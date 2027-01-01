"""BVH triangle-pair overlap checks, independent of rendering. Run after motion.mjs --contacts."""
import bpy,json,csv,numpy as np,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent;review=p.parent/'Review'
raw=json.loads((p/'ranges.tmp').read_text('utf8'))
start,end=raw['start'],raw['end']
pr={t['name']:np.array(t['pivot']) for t in raw['pivots']}
obj={int(n[-4:]):v for n,v in raw['obj'].items()}
V=np.fromfile(p/'vert.tmp',np.float32).reshape(-1,9)[:,:3]
I=np.fromfile(p/'tri.tmp',np.uint32).reshape(-1,3)
used=[844,848,849,850,938,939,940,941,942,944,946,962,964]
def region(j,pi,tri):
 if j in (844,848):
  side='R'if j==844 else 'L'
  a=pr['DEF-Wrist.'+side]
  along=pr['DEF-Finger_Middle1.'+side]-a
  u=(pi-a)@(along/np.linalg.norm(along)) > .015
  tri=tri[u[tri].sum(axis=1)>=2]
 ids,map=np.unique(tri.ravel(),return_inverse=True)
 return ids,map.reshape(-1,3).tolist()
def contact(pp,idx):
 trees={n:BVHTree.FromPolygons(pp[n][i].tolist(),tri,all_triangles=True)for n,(i,tri)in idx.items()if n not in (962,964)}
 def hits(n,others):
  return sum(len(trees[n].overlap(trees[j])) for j in others)
 d={}
 for a,hand,sleeve,cuff,sole in [('L',848,938,941,962),('R',844,939,942,964)]:
  d.update({k+a:hits(x,targets)for k,x,targets in [('handLeg',hand,[849]),('handLining',hand,[850]),('handSkirt',hand,[940,944,946]),('cuffSkirt',cuff,[940,944,946]),('sleeveWaist',sleeve,[940]),('sleeveSkirt',sleeve,[944,946])]})
  d['soleMinMM'+a]=round(float(pp[sole][:,2].min())*1000,4)
 return d
def write(tag,arr):
 rows=[dict(frame=k,**v)for k,v in arr.items()]
 with (review/(tag+'.csv')).open('w',newline='',encoding='utf-8-sig')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def summary(arr,a,b):
 rows=[arr[k]for k in range(a,b+1)]
 out={'frames':len(rows)}
 for name in rows[0]:
  x=[r[name]for r in rows]
  if name.startswith('sole'):out[name]=min(x)
  else:out[name]=dict(hitFrames=sum(v>0 for v in x),peakPairs=max(x),peakFrame=x.index(max(x))+a if max(x) else None)
 return out
index={}
for j in used:
 a,n=obj[j]
 tri=I[(I[:,0]>=a)&(I[:,0]<a+n)]-a
 assert tri.max()<n
 index[j]=region(j,V[a:a+n],tri)
samples=np.memmap(p/'motion.tmp',dtype='float32',mode='r',shape=(576,end-start,3))
data={}
for t,x in enumerate(samples,701):
 pp={n:x[z-start:z-start+l]for n,(z,l)in obj.items()if n in used}
 data[t]=contact(pp,index)
 if t%72==0:print(t,flush=True)
write('contacts',data)
segments={'full':(701,1276),'wave':(719,784),'bow':(813,883),'sit':(900,958),'seated':(965,1021),'rise':(1029,1075),'transition':(1076,1091),'walk':(1092,1246)}
report={'web':{s:summary(data,a,b)for s,(a,b)in segments.items()},'markers':{k:data[k]for k in (719,736,750,758,784,813,844,883,915,928,1000,1057,1058,1065,1082,1192)}}
(review/'contacts.json').write_text(json.dumps(report,indent=1),'utf8')
print('web',report['web']['full'],flush=True)
# Independent turn in the two Blender runtime projects; do not load the web motion or main-only Fit.
def points(o,dg):
 o=o.evaluated_get(dg);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',P.ravel());M=np.array(o.matrix_world,'f')
 return P@M[:3,:3].T+M[:3,3]
ref={};refdata={};motions={};hashes={};peaks={};shift={}
for version in (42,43):
 f=p.parents[1]/('V'+str(version))/('基石少女-V%d-游戏运行版.blend'%version)
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 hashes[str(version)]=hashlib.sha256(f.read_bytes()).hexdigest()
 s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
 OB={j:s.objects['Game_%04d'%j]for j in used};idx={}
 for j,o in OB.items():
  mesh=o.data;mesh.calc_loop_triangles()
  tri=np.empty((len(mesh.loop_triangles),3),'i');mesh.loop_triangles.foreach_get('vertices',tri.ravel())
  idx[j]=region(j,points(o,dg),tri)
 for frame in range(1301,1398):
  s.frame_set(frame)
  pp={j:points(o,dg)for j,o in OB.items()}
  if version==42:
   ref[frame]=pp;refdata[frame]=contact(pp,idx)
  else:
   motions[frame]=contact(pp,idx)
   peaks[frame]=max(float(np.linalg.norm(pp[j]-ref[frame][j],axis=1).max())*1000 for j in used)
   shift[frame]=float(np.linalg.norm(pp[848]-ref[1301][848],axis=1).max())*1000
 print('independent turn',version,s.frame_end,s.name,flush=True)
write('hold_turn',motions)
report['turn']={'projects':hashes,'sampled_objects':used,'maxVertexDeltaMM':max(peaks.values()),'maxLeftHandTravelMM':max(shift.values()),'sameContactCounts':refdata==motions,'summary':summary(motions,1301,1397),'F1344':motions[1344]}
(review/'contacts.json').write_text(json.dumps(report,indent=1),'utf8')
print('turned',report['turn'],flush=True)
