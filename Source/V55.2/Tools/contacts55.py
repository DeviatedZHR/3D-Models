"""V55.2 hair audit. -- R1 100 read for saved candidate. -- T1 100 test quick applies sculpt.py in memory to F1.
-- T1 100 temp quick reads Temp/T1.blend. Test sizes: quick=2, default=9, scan=172 frames, full=188 cases.
Pair columns are counts of overlapping triangle pairs, NOT counts of frames.
The five old side locks are retained. We compare their full contacts with the main hair separately from self-pairs.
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
 # Isolate scratch names in the sculpt script while keeping the same Blender data blocks.
 ns=dict(globals())
 sculpt_script=base/'Tools/sculpt.py'
 exec(compile(sculpt_script.read_text('utf8'),str(sculpt_script),'exec'),ns)
 update()
locks=s.objects['K2 / F1.SideLocks']
o=obj('0538');key=o.data.shape_keys.key_blocks[-1]
assert key.name=='V552 · 侧后聚束' and key.value==1 and not key.mute
assert len(locks.data.vertices)==2960 and not locks.hide_render
assert o.data.shape_keys.key_blocks['V551 · 耳侧回弯与发梢收束'].value==1
def lock_bands(pairs,lt):
 # Each F1 lock is a swept 37 x 16 grid indexed from root to tip.
 low=[37]*5;high=[-1]*5;counts=[0]*5
 for i,_ in pairs:
  ids=lt[i];k=int(ids[0]//592)
  counts[k]+=1
  low[k]=min(low[k],int(ids.min()%592)//16);high[k]=max(high[k],int(ids.max()%592)//16)
 return [[counts[k],low[k],high[k]] if counts[k] else [0,None,None] for k in range(5)]
def geom(o):
 ob=evaluate(o);m=ob.data;M=np.array(ob.matrix_world)
 a=np.empty((len(m.vertices),3),np.float32);m.vertices.foreach_get('co',a.ravel())
 m.calc_loop_triangles();tris=np.empty((len(m.loop_triangles),3),np.int32);m.loop_triangles.foreach_get('vertices',tris.ravel())
 return a@M[:3,:3].T+M[:3,3],tris
def bvh(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True,epsilon=0.)
def test(a,b,tf):
 # Changed triangles only. Count disjoint-index self intersections, ignore mesh neighbours.
 tr=bvh(a,tf)
 pairs={n:{tuple(x) for x in tr.overlap(t)} for n,t in b.items()}
 return pairs
def unit(v):
 return v/np.maximum(1.e-18,np.linalg.norm(v,axis=1)[:,None])
def norm(p,t):
 u=p[t];return np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
def ratio(p,t):
 return np.linalg.norm(p[t]-p[t[:,[1,2,0]]],axis=-1)
check=['0010','0422','0423','0539','0009','0972','0940','0943','0974','0937','0938','0939','0948','0949','0950','0954','0958','0000','0012']
pins=[o1 for o1 in s.objects if o1.type=='MESH' and not o1.hide_render and o1.name.startswith('K2 / 05') and 540<=int(o1.name[5:9])<=558]
def inspect(j,k):
 s.frame_set(j);face(*k)
 key.value=0;update()
 p,t=geom(o)
 key.value=1;update()
 q,t2=geom(o);assert np.array_equal(t,t2)
 delta=np.linalg.norm(p-q,axis=1)
 active=delta>1.e-7
 sel=active[t].any(axis=1);tf=t[sel]
 assert len(tf), 'No evaluated 0538 vertices displaced by the R1 key.'
 lp,lt=geom(locks)
 lo=np.minimum(np.minimum(p[tf].min(axis=(0,1)),q[tf].min(axis=(0,1))),lp.min(0))-.025
 hi=np.maximum(np.maximum(p[tf].max(axis=(0,1)),q[tf].max(axis=(0,1))),lp.max(0))+.025
 def near(ob):
  ev=evaluate(ob);bb=np.array([ev.matrix_world@Vector(v) for v in ev.bound_box])
  return np.all((bb.min(axis=0)<hi)&(bb.max(axis=0)>lo))
 a={ob.name[5:].removesuffix('.001'):bvh(*geom(ob)) for ob in s.objects if ob.type=='MESH' and not ob.hide_render and ob!=o and ob!=locks and ob.name!='K2 / R1.Sweeps' and ob not in pins and near(ob)}
 for pin in pins:a[pin.name]=bvh(*geom(pin))
 tr=bvh(lp,lt)
 pairmap={n:tr.overlap(u) for n,u in a.items()}
 lc={n:len(arr) for n,arr in pairmap.items() if arr}
 main0=bvh(p,t);main1=bvh(q,t)
 before=set(map(tuple,tr.overlap(main0)));li=set(map(tuple,tr.overlap(main1)))
 extra=li-before;resolved=before-li
 junctions=dict(counts=[len(before),len(li),len(extra),len(resolved)],
     before=lock_bands(before,lt),after=lock_bands(li,lt),new=lock_bands(extra,lt))
 for _,tri in extra:lock_changed.update(t[tri].tolist())
 lc['0538']=len(li)
 if j==171 and not k:
  for name,prs in [('0538',li)]+list(pairmap.items()):
   if not prs:continue
   for v in range(5):
    indexes=sorted({int(w) for aa,bb in prs for w in lt[aa] if lt[aa,0]//592==v})
    if indexes:print('root',name,v,((min(indexes)%592)//16,(max(indexes)%592)//16),np.round(lp[indexes].mean(0)*1000,1),flush=True)
 lc['root_links']=[0]*5
 for i,b in li:lc['root_links'][lt[i,0]//592]+=1
 lc['between_locks']=sum(not set(lt[i]).intersection(lt[l]) for i,l in tr.overlap(tr))
 lc['min_area_um2']=float(np.linalg.norm(norm(lp,lt),axis=1).min()*5e11)
 hits0=test(p,a,tf);hits1=test(q,a,tf)
 for x,hits,main in [(p,hits0,main0),(q,hits1,main1)]:
  result=bvh(x,tf).overlap(main);hits['self']={(i,l) for i,l in result if not any(v in t[l] for v in tf[i])}
 for n in hits1:
  if hits1[n]-hits0[n]:
   for i,l in hits1[n]-hits0[n]:
    marked.update(tf[i].tolist())
    if n=='self':marked.update(t[l].tolist())
    else:external.update(tf[i].tolist())
 cs={n:[len(hits0[n]),len(hits1[n]),len(hits1[n]-hits0[n]),len(hits0[n]-hits1[n])] for n in hits0 if hits0[n] or hits1[n] or n in check+['self']}
 u,w=norm(p,tf),norm(q,tf);mask=np.linalg.norm(u,axis=1)>1.e-11
 a0,a1=ratio(p,tf),ratio(q,tf);idx=a0>1.e-4
 return dict(frame=j,blend=k,locks=lc,lock_main=junctions,points=int(active.sum()),triangles=int(sel.sum()),max_mm=float(delta.max()*1.e3),contacts=cs,flips=int(((unit(u)[mask]*unit(w)[mask]).sum(axis=1)<0).sum()),collapse=int((np.linalg.norm(w,axis=1)[mask]<1.e-11).sum()),length_range=[float((a1[idx]/a0[idx]).min()),float((a1[idx]/a0[idx]).max())])
assert key.value==1 and len(pins)>0
data=[];marked=set();external=set();lock_changed=set()
for j in (range(172) if mode=='read' or 'scan' in args or 'full' in args else [171,37] if 'quick' in args else [171,37,85,160,0,19,56,107,125]):
 data.append(inspect(j,()))
 if j%32==0:print(j,data[-1],flush=True)
for j in ((37,85,160,171) if mode=='read' or 'full' in args else []):
 for k in ((.52,),(1.,),(.18,.7,.53,.18,.09),(.33,.5,.19,-.5,-.25)):
  data.append(inspect(j,k))
summary={'cases':len(data),'pins':len(pins),'columns':['before','after','new_pair','resolved_pair'],'max_displacement_mm':max(x['max_mm'] for x in data),'flips':sum(x['flips'] for x in data),'collapse':sum(x['collapse'] for x in data),'pairs':{k:np.array([r['contacts'].get(k,[0]*4) for r in data]).sum(axis=0).tolist() for k in sorted(set().union(*(r['contacts'].keys() for r in data)))}}
summary['locks_max']={n:max(r['locks'].get(n,0) for r in data) for n in set().union(*(x['locks'].keys() for x in data))-{'root_links','min_area_um2'}}
summary['locks_min_root_links']=np.array([r['locks']['root_links'] for r in data]).min(0).tolist()
summary['locks_min_area_um2']=min(r['locks']['min_area_um2'] for r in data)
summary['lock_main_pairs']=np.sum([r['lock_main']['counts'] for r in data],axis=0).tolist()
summary['lock_main_columns']=['pair_count','first_ring','last_ring']
summary['lock_main_rings_before']=[max((r['lock_main']['before'][k][2] for r in data if r['lock_main']['before'][k][0]),default=None) for k in range(5)]
summary['lock_main_rings_after']=[max((r['lock_main']['after'][k][2] for r in data if r['lock_main']['after'][k][0]),default=None) for k in range(5)]
print('summary',summary,flush=True)
(base/'Audit'/('outside-'+tag+'.json')).write_text(json.dumps(sorted(external)),'utf8')
(base/'Audit'/('junctions-'+tag+'.json')).write_text(json.dumps(sorted(lock_changed)),'utf8')
(base/'Audit'/('exposed-'+tag+'.json')).write_text(json.dumps(sorted(marked)),'utf8')
(base/'Audit'/('contacts-'+tag+'.json')).write_text(json.dumps(dict(summary=summary,details=data),indent=1),'utf8')
