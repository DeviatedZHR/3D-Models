"""V55.2. Read-only swept lock test.
-- T3 100 test quick runs sculpt.py in F1. -- R1 100 read full checks the saved candidate.
Each 656-vertex strand has 41 rings of 16 vertices. Ring 0 is the root.
Reported overlaps count triangle pairs, not frames. Contact bands are occupied rings of
intersecting triangles. The first 0538 band is the candidate insertion into the main hair;
any disjoint bands and the most distal touched ring are reported without hiding them.
"""
from pathlib import Path
import sys,bpy,math,json,time,hashlib
import mathutils,numpy as np
from mathutils import Vector,Matrix,Euler
from math import radians
base=Path(__file__).resolve().parents[1];root=base.parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tag=args[0] if args else 'R1'
detail=int(args[1]) if len(args)>1 else 100
mode=args[2] if len(args)>2 else 'read'
assert tag.replace('-','').replace('_','').isalnum()
assert mode in ('read','temp','test')
(base/'Audit').mkdir(exist_ok=True)
if mode=='read':
 path=base/'Blender'/('基石少女-V55.2-'+tag+'.blend')
elif mode=='temp':
 path=base/'Temp'/(tag+'.blend')
else:
 path=root/'V55.1/Blender/基石少女-V55.1-F1.blend'
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='cf15011c2b13f51f827f18fb029aac1e5cfc5a45bf546b773d7d4e97c729c6a4'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(171)
def obj(id):return next(o for o in s.objects if o.name.startswith('K2 / '+id+'.') or o.name=='K2 / '+id)
def evaluate(o):return o.evaluated_get(bpy.context.evaluated_depsgraph_get())
def avg(ps):return sum(ps,Vector())/len(ps)
def centers():
 f=evaluate(obj('0010'));m=f.data
 ids={i for p in m.polygons if p.material_index==1 for i in p.vertices}
 vs=[f.matrix_world@m.vertices[i].co for i in ids]
 return [avg([v for v in vs if v.x*sign>0]) for sign in [-1,1]]
def update():bpy.context.view_layer.update()
def face(b=0,smile=0,joy=0,x=0,y=0):
 for id in ('0010','0012','0422','0423'):
  o=obj(id);ks=o.data.shape_keys.key_blocks
  for n,v in dict(Blink=b,LidArc=1-abs(2*b-1),HappyLid=b*joy,Smile=smile,Joy=joy,LookUp=max(0,y),LookDown=max(0,-y),LookLeft=max(0,-x),LookRight=max(0,x)).items():
   if n in ks:ks[n].value=v
 update()
update()
from mathutils.bvhtree import BVHTree
if mode=='test':
 ns=dict(globals())
 sculpt_script=base/'Tools/sculpt.py'
 exec(compile(sculpt_script.read_text('utf8'),str(sculpt_script),'exec'),ns)
 update()
target=s.objects['K2 / R1.Sweeps'];main=obj('0538')
assert target.type=='MESH' and not target.hide_render
N=656;R=16;n=len(target.data.vertices)//N
assert n in (2,4) and len(target.data.vertices)==N*n
others=sorted([ob for ob in s.objects if ob.type=='MESH' and ob!=target and not ob.hide_render],key=lambda x:x.name)
assert main in others and s.objects['K2 / F1.SideLocks'] in others
def world(ev):
 m=ev.data;M=np.asarray(ev.matrix_world)
 a=np.empty((len(m.vertices),3),'f')
 if len(a):m.vertices.foreach_get('co',a.ravel())
 pts=a@M[:3,:3].T+M[:3,3]
 assert np.isfinite(pts).all(),ev.name
 return pts
def tris(ev):
 m=ev.data;m.calc_loop_triangles();t=np.empty((len(m.loop_triangles),3),'i')
 if len(t):m.loop_triangles.foreach_get('vertices',t.ravel())
 return t
def tree(a,t):
 return BVHTree.FromPolygons(a.tolist(),t.tolist(),all_triangles=True,epsilon=0.)
def bands(rr):
 ans=[]
 for j in sorted(set(map(int,rr))):
  if not ans or j>ans[-1][1]+1:ans.append([j,j])
  else:ans[-1][1]=j
 return ans
def label(ob):
 if ob==main:return '0538'
 if ob.name=='K2 / F1.SideLocks':return 'F1.SideLocks'
 return ob.name
def inspect(j,k):
 s.frame_set(j);face(*k)
 dg=bpy.context.evaluated_depsgraph_get();ev=target.evaluated_get(dg)
 x=world(ev);t=tris(ev)
 assert len(x)==N*n and len(t)>0
 strand=t[:,0]//N
 assert (t//N==strand[:,None]).all()
 r=(t%N)//R
 assert np.max(r.max(1)-r.min(1))<=1
 a=x[t];area=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=-1)*5e11
 lo=x.min(0)-1.e-6;hi=x.max(0)+1.e-6
 tr=tree(x,t)
 entries=[{} for _ in range(n)];overlaps={};tested=0
 def add(me,key,ii):
  # Per-target contact extent. For inter-strand/self pairs include both sides.
  if not len(ii):return
  rr=r[ii];deep=int(rr.max())
  v=np.unique(t[ii][rr==deep])
  entries[me][key]={'triangle_pairs':len(ii),'bands':bands(rr.ravel()),'deepest_ring':deep,
    'deepest_local_vertices':(v%N).tolist(),'deepest_mean_mm':np.round(x[v].mean(0)*1.e3,2).tolist()}
 for ob in others:
  e=ob.evaluated_get(dg)
  p=world(e)
  if not len(p) or (p.min(0)>hi).any() or (p.max(0)<lo).any():continue
  faces=tris(e)
  if not len(faces):continue
  tested+=1
  pairs=tr.overlap(tree(p,faces))
  if not pairs:continue
  key=label(ob);overlaps[key]=len(pairs)
  ii=np.array([i for i,_ in pairs],dtype=int)
  for me in range(n):add(me,key,ii[strand[ii]==me])
 own=sorted({(min(i,h),max(i,h)) for i,h in tr.overlap(tr) if i!=h and set(t[i]).isdisjoint(t[h])})
 links={};self_count=0
 for i,h in own:
  ia,ib=map(int,(strand[i],strand[h]))
  if ia==ib:self_count+=1
  links.setdefault((ia,ib),[]).append(i)
  links.setdefault((ib,ia),[]).append(h)
 for (ia,ib),ii in links.items():
  add(ia,'self' if ia==ib else 'strand_'+str(ib),ii)
  if ia==ib:entries[ia]['self']['triangle_pairs']//=2
 stats=[]
 for me in range(n):
  ids=np.where(strand==me)[0];tiny=ids[area[ids]<5.]
  worst=int(ids[np.argmin(area[ids])])
  stats.append(dict(strand=me,contacts=entries[me],min_area_um2=float(area[worst]),min_area_rings=bands(r[worst]),
    below_5_um2=int(len(tiny)),below_5_um2_bands=bands(r[tiny].ravel()),degenerate=int((area[ids]<1.e-4).sum())))
 return dict(frame=j,blend=k,checked=len(others),narrow_phase=tested,overlaps=overlaps,
    self_pairs=self_count,between_strands=len(own)-self_count,strands=stats)
def short(row):
 lines=[]
 for e in row['strands']:
  items=[]
  for name,a in e['contacts'].items():
   span=','.join(str(i)+'-'+str(j) for i,j in a['bands'])
   items.append('%s:%s/%d@%s'%(name.replace('K2 / ','').removesuffix('.001'),span,a['triangle_pairs'],a['deepest_mean_mm']))
  lines.append('S%d %s min %.3g um2'%(e['strand'],' '.join(items) or 'clear',e['min_area_um2']))
 print('F%03d '%row['frame']+' | '.join(lines),flush=True)
full='full' in args or (mode=='read' and 'quick' not in args and 'scan' not in args)
frames=range(172) if full or 'scan' in args else [171,37] if 'quick' in args else [171,37,85,160,0,19,56,107,125]
rows=[]
for j in frames:
 row=inspect(j,());rows.append(row)
 if len(frames)<=9 or j in (0,37,85,160,171):short(row)
if full:
 for j in (37,85,160,171):
  for k in ((.52,),(1.,),(.18,.7,.53,.18,.09),(.33,.5,.19,-.5,-.25)):rows.append(inspect(j,k))
names=sorted({k for row in rows for k in row['overlaps']})
sums={k:sum(row['overlaps'].get(k,0) for row in rows) for k in names}
profiles=[]
for me in range(n):
 states=[row['strands'][me] for row in rows]
 hair=[e['contacts'].get('0538',{}) for e in states]
 deepest=max((q.get('deepest_ring',-1) for q in hair),default=-1)
 profiles.append(dict(strand=me,main_min_pairs=min(q.get('triangle_pairs',0) for q in hair),
    main_max_ring=deepest,main_max_frame=next((row['frame'] for row,q in zip(rows,hair) if q.get('deepest_ring')==deepest),None),
    main_split_cases=sum(len(q.get('bands',[]))>1 for q in hair),min_area_um2=min(e['min_area_um2'] for e in states)))
summary=dict(cases=len(rows),other_meshes=len(others),strands=n,pairs=sums,
 external_pairs=sum(v for k,v in sums.items() if k!='0538'),self_pairs=sum(a['self_pairs'] for a in rows),
 between_strands=sum(a['between_strands'] for a in rows),
 degenerate=sum(e['degenerate'] for a in rows for e in a['strands']),
 below_5_um2=sum(e['below_5_um2'] for a in rows for e in a['strands']),
 min_area_um2=min(p['min_area_um2'] for p in profiles),profiles=profiles)
out=base/'Audit'/('swept-'+tag+'.json')
out.write_text(json.dumps(dict(summary=summary,details=rows,source=str(path),mode=mode,
 tested_meshes=[o.name for o in others],notes='Ring 0=root, 40=tip. 0538 insertion bands reported separately; review distal and disjoint bands. Shared-vertex self-neighbours excluded. Areas in um²: degenerate < 0.0001; warning < 5.'),ensure_ascii=False,indent=1,allow_nan=False),'utf8')
print('Sweeps',len(rows),'cases, external/self/between/degenerate',summary['external_pairs'],summary['self_pairs'],summary['between_strands'],summary['degenerate'],'main distal rings',[a['main_max_ring'] for a in profiles],flush=True)
