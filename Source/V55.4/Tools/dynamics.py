"""Read-only kinematic and contact diagnostics."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
def tool(n):return (base/'Tools'/(n+'.py')).read_text('utf8')
exec(tool('move'))
file_sha=hashlib.sha256(path.read_bytes()).hexdigest()
if mode=='test':
 animate554()
 if tag not in ('T1','T2') and (base/'Tools/follow.py').exists():
  exec(tool('follow'));follow554(s,ks,first,last,fits=False)
 if (base/'Tools/eyes.py').exists():exec(tool('eyes'));express()
from mathutils.bvhtree import BVHTree
def mesh(id):
 m=evaluate(obj(id));M=m.matrix_world;d=m.data
 verts=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',verts.ravel())
 verts=verts@np.array(M.to_3x3()).T+np.array(M.translation)
 return d,verts
def tree(id):
 d,v=mesh(id);return BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in d.polygons],all_triangles=False)
def angles(a,b):return round(degrees(a.angle(b)),4)
def inspect(f):
 s.frame_set(f);update();P=evaluate(ks).pose.bones
 names=['Shoulder','UpperArm_1','Forearm_1','Wrist','Finger_Middle1','Finger_Index1','Finger_Pinky1']
 q={k:np.array(P['DEF-'+k+'.R'].head).tolist() for k in names}
 shoulder,upper,elbow,wrist,mid,index,pinky=[Vector(q[n]) for n in names]
 u=elbow-upper;v=wrist-elbow;h=mid-wrist
 normal=(index-pinky).cross(h).normalized()
 H=P['DEF-Head'].matrix
 vals=dict(frame=f,elbow=angles(u,v),wrist=angles(v,h),palm=angles(normal,fwd),upper=angles(u,-z),roll=angles((H.to_3x3()@ks.data.bones['DEF-Head'].matrix_local.to_3x3().inverted())@z,z),coords=q)
 vals['rot']={n:list(P['DEF-'+n+'.R'].matrix.to_quaternion()) for n in ('UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist')}
 if detail:
  if f>=first:
   onHead=P['DEF-Head'].matrix @ ks.data.bones['DEF-Head'].matrix_local.inverted()
   testids=('0538','F1.SideLocks')
   vals['feet']={k:np.round(mesh(k)[1].min(axis=0),7).tolist() for k in ('0962','0964')}
   vals['file']=file_sha
   vals['sole_delta_mm']={k:float(np.max(np.linalg.norm(mesh(k)[1]-sole[k],axis=1))*1000) for k in sole}
   vals['ankles']=[list(P['DEF-Foot.'+suffix].head) for suffix in ('L','R')] if 'DEF-Foot.R' in P else []
   vals['head_guide']=list(P['DEF-Head'].head)
   vals['expression']={k:obj('0010').data.shape_keys.key_blocks[k].value for k in ('Blink','HappyLid','Smile','Joy')}
   vals['hair_lights']={k:len(mesh(k)[1]) for k in testids}
   vals['drivers_valid']=all(l.is_valid for g in bpy.data.node_groups if g.name.startswith(('55 · ','551 · ','552 · ')) and g.animation_data for l in g.animation_data.drivers)
   assert vals['drivers_valid']
  pairs=[('0938','0538'),('0936','0538'),('0942','F1.SideLocks'),('0939','F1.SideLocks'),('0942','0010'),('0936','0010'),('0941','0010'),('0942','0009'),('0942','0948'),('0942','0949'),('0942','0950'),('0939','0948'),('0942','0941'),('0938','0939'),('0941','0538'),('0938','0972'),('0939','0972'),('0941','0972'),('0942','0972'),('0939','0538'),('0942','0538'),('0939','0940'),('0936','0942'),('0939','0937'),('0939','0943'),('0942','0940'),('0942','0937'),('0942','0943'),('0939','0954'),('0936','0956'),('0941','0940'),('0538','0937'),('0538','0940'),('0538','0943')]
  ts={k:tree(k) for k in {i for a in pairs for i in a}}
  vals['pairs']={'/'.join(k):len(ts[k[0]].overlap(ts[k[1]])) for k in pairs}
  for k in ('0939','0938'):
   b=ts[k]
   de,pt=mesh(k)
   vals['self'+k]=sum(1 for i,j in b.overlap(b) if i<j and not set(de.polygons[i].vertices).intersection(de.polygons[j].vertices))
  for k in ('0941','0942'):
   tt=ts[k];de,pt=mesh(k)
   good=[(i,j) for i,j in tt.overlap(tt) if i<j and not set(de.polygons[i].vertices).intersection(de.polygons[j].vertices)]
   vals['self'+k]=sum(1 for i,j in good if np.linalg.norm(pt[list(de.polygons[i].vertices)][:,None,:]-pt[list(de.polygons[j].vertices)][None,:,:],axis=2).min()>1e-6)
  n,f,b=[mesh(k)[1] for k in ('0009','0010','0972')]
  vals['seam']=max(float(np.linalg.norm(l-r,axis=1).max()*1e3) for l,r in [(n[up[0]],f[up[1]]),(n[lo[0]],b[lo[1]]),(f[ear[0]],f[ear[1]])])
 return vals
pairs=json.loads((root/'3D角色网页/基石少女-V54.1-互动测试/neck/map.json').read_bytes())
up,lo,ear=[np.asarray(pairs[k]).T for k in ('up','low','ear')]
s.frame_set(first);update();sole={k:mesh(k)[1].copy() for k in ('0962','0964')}
data=[]
for i in ([0,37,73,82,85,91,98,105,115,171]+list(range(first,last+1)) if detail!=2 else [171,85,194,199,204,208,216,225,239,245,252,275,300,320,346]):
 data.append(inspect(i))
 if i%30==0:print(i,flush=True)
(base/'Audit'/(tag+'-dynamics.json')).write_text(json.dumps(data,indent=1),'utf8')
print('Saved',len(data),flush=True)
