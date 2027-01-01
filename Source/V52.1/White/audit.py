"""Static dress fit audit via Blender triangle intersection tests."""
from pathlib import Path
import numpy as np,json,hashlib,sys
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;R=D.parents[1]
P={int(k[-4:]):q for k,q in dict(np.load(R/'V52/Fit/fit-V52.npz')).items()}
F={int(k):q for k,q in dict(np.load(R/'V51.1/Temp/tri.npz')).items()if k.isnumeric()}
q=np.load(D/'white.npz')
p=q['Dress_p'];f=q['Dress_f']
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
s=tree(p,f)
def hits(t,selfpair=False):
 a=np.array([(j,k)for j,k in s.overlap(t)if not selfpair or (j<k and not set(f[j])&set(f[k]))],int)
 return a
def show(k,a):
 if not len(a):return
 x=p[f[a[:,0]]].mean(1)*1e3
 print(k,len(a),x.min(0).round(2),x.max(0).round(2),a[:8].tolist())
report={'dress_sha256':hashlib.sha256((D/'white.npz').read_bytes()).hexdigest()}
a=hits(s,True);show('self',a);report['self']=len(a)
contact={};tests=[k for k in P if k not in (946,947,975)]
for k in tests:
 t=tree(P[k],F[k]);a=hits(t)
 if len(a):show(k,a);contact[k]=len(a)
 if k==972:
  d=np.array([t.find_nearest(v.tolist())[3] for v in p])*1000
  report['min_body_vertex_surface_mm']=float(d.min())
  print('body min',d.min(),p[d.argmin()]*1e3)
report.update(tested=tests,contacts=contact)
v=p[f]*1e3;x,y,z=v.transpose(1,0,2);area=np.linalg.norm(np.cross(y-x,z-x),axis=1)*.5
print('area',area.min(),v[area.argmin()])
report['min_area_mm2']=float(area.min())
# Collar and skirt are unified. Validate vertex links, orientation, boundary membership and support maps.
from collections import defaultdict,Counter
adj=defaultdict(set); fans=defaultdict(list); oriented=Counter()
for a,b,c in f:
 for i,j,k in ((a,b,c),(b,c,a),(c,a,b)):
  adj[i].add(j);adj[j].add(i)
  oriented[i,j]+=1
  fans[i].append((j,k))
def flooded(a):
 st=[next(iter(a))];seen=set(st)
 while st:
  v=st.pop()
  for w in a[v]:
   if w not in seen:seen.add(w);st.append(w)
 return len(seen)
assert flooded(adj)==len(p) and max(oriented.values())==1
for i in fans:
 link=defaultdict(set)
 for j,k in fans[i]:link[j].add(k);link[k].add(j)
 assert flooded(link)==len(link)
 assert all(1<=len(neigh)<=2 for neigh in link.values())
 assert sum(len(neigh)==1 for neigh in link.values())in [0,2]
seams=np.load(D/'seams.npz')
borders=set((a,b)for a,b in oriented if (b,a)not in oriented)
for key in seams.files:
 loop=seams[key]
 for a,b in zip(loop,np.roll(loop,-1)):
  if key=='waist':assert oriented[a,b]==oriented[b,a]==1
  else:borders.remove((a,b))
assert not borders
report['topology']=dict(components=1,vertices=len(p),faces=len(f),waist_shared_edges=len(seams['waist']),boundary_lengths={k:len(seams[k])for k in seams.files if k.startswith('rim')},disconnected_fans=0,nonmanifold_edges=0)
mp=np.load(D/'origin.npz');src=mp['source'];vt=mp['vertex'];a=np.zeros_like(p,dtype=float)
for i in [946,947,975]:
 m=(src==i)&(vt>=0)
 a[m]=P[i][vt[m]]
a[vt<0]=P[947][mp['new_centre_ids']].astype(float).mean(0)
err=np.max(np.linalg.norm(a*1000+mp['offset_mm']-p.astype(float)*1000,axis=1))
assert err<.001
report['origin_error_mm']=float(err)
report['other_inputs']={}
def record(path,pairs):
 report['other_inputs'][str(path.relative_to(D.parent)).replace(chr(92),'/')]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'crossings':pairs}
for name in ['S1','S2','S3']:
 path=D.parent/'Shoulder'/(name+'.npz')
 if not path.is_file():continue
 with np.load(path)as q:
  cases={int(k[-4:]):q[k] for k in q if int(k[-4:])in tests}
 coll={}
 for k,v in cases.items():
  if np.array_equal(v,P[k]):continue
  a=hits(tree(v,F[k]))
  if len(a):coll[k]=len(a)
 record(path,coll)
path=D.parent/'Tailor/outer.npz'
if path.is_file():
 coll={}
 with np.load(path)as q:
  for key in q:
   if key=='coat':tri=F[940]
   elif key.endswith('_p'):tri=q[key[:-2]+'_f']
   else:continue
   a=hits(tree(q[key],tri))
   if len(a):coll[key]=len(a)
 record(path,coll)
print(report['topology'],report['origin_error_mm'],report['other_inputs'])

(D/'audit.json').write_text(json.dumps(report,indent=2),'utf8')

