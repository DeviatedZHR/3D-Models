from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
from mathutils.bvhtree import BVHTree
import numpy as np
if mode=='test':
 exec((base/'Tools/curl.py').read_text('utf8'))
 exec((base/'Tools/sidelocks.py').read_text('utf8'))
locks=s.objects['K2 / F1.SideLocks']
o=obj('0538');key=o.data.shape_keys.key_blocks['V551 · 耳侧回弯与发梢收束']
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
 lp,lt=geom(locks)
 lo=np.minimum(p[tf].min(axis=(0,1)),lp.min(0))-.025;hi=np.maximum(p[tf].max(axis=(0,1)),lp.max(0))+.025
 def near(ob):
  ev=evaluate(ob);bb=np.array([ev.matrix_world@Vector(v) for v in ev.bound_box])
  return np.all((bb.min(axis=0)<hi)&(bb.max(axis=0)>lo))
 a={ob.name[5:].removesuffix('.001'):bvh(*geom(ob)) for ob in s.objects if ob.type=='MESH' and not ob.hide_render and ob!=o and ob!=locks and ob not in pins and near(ob)}
 for pin in pins:a[pin.name]=bvh(*geom(pin))
 tr=bvh(lp,lt)
 pairmap={n:tr.overlap(u) for n,u in a.items()}
 lc={n:len(arr) for n,arr in pairmap.items() if arr}
 li=tr.overlap(bvh(q,t))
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
 for x,hits in [(p,hits0),(q,hits1)]:
  result=bvh(x,tf).overlap(bvh(x,t));hits['self']={(i,l) for i,l in result if not any(v in t[l] for v in tf[i])}
 for n in hits1:
  if hits1[n]-hits0[n]:
   for i,l in hits1[n]-hits0[n]:
    marked.update(tf[i].tolist())
    if n=='self':marked.update(t[l].tolist())
 cs={n:[len(hits0[n]),len(hits1[n]),len(hits1[n]-hits0[n]),len(hits0[n]-hits1[n])] for n in hits0 if hits0[n] or hits1[n] or n in check+['self']}
 u,w=norm(p,tf),norm(q,tf);mask=np.linalg.norm(u,axis=1)>1.e-11
 a0,a1=ratio(p,tf),ratio(q,tf);idx=a0>1.e-4
 return dict(frame=j,blend=k,locks=lc,points=int(active.sum()),triangles=int(sel.sum()),max_mm=float(delta.max()*1.e3),contacts=cs,flips=int(((unit(u)[mask]*unit(w)[mask]).sum(axis=1)<0).sum()),collapse=int((np.linalg.norm(w,axis=1)[mask]<1.e-11).sum()),length_range=[float((a1[idx]/a0[idx]).min()),float((a1[idx]/a0[idx]).max())])
assert key.value==1 and len(pins)>0
data=[];marked=set()
for j in (range(172) if mode=='read' or 'scan' in args else [171,37] if 'quick' in args else [171,37,85,160,0,19,56,107,125]):
 data.append(inspect(j,()))
 if j%32==0:print(j,data[-1],flush=True)
for j in ((37,85,160,171) if mode=='read' else []):
 for k in ((.52,),(1.,),(.18,.7,.53,.18,.09),(.33,.5,.19,-.5,-.25)):
  data.append(inspect(j,k))
summary={'cases':len(data),'pins':len(pins),'columns':['before','after','new_pair','resolved_pair'],'max_displacement_mm':max(x['max_mm'] for x in data),'flips':sum(x['flips'] for x in data),'collapse':sum(x['collapse'] for x in data),'pairs':{k:np.array([r['contacts'].get(k,[0]*4) for r in data]).sum(axis=0).tolist() for k in sorted(set().union(*(r['contacts'].keys() for r in data)))}}
summary['locks_max']={n:max(r['locks'].get(n,0) for r in data) for n in set().union(*(x['locks'].keys() for x in data))-{'root_links','min_area_um2'}}
summary['locks_min_root_links']=np.array([r['locks']['root_links'] for r in data]).min(0).tolist()
summary['locks_min_area_um2']=min(r['locks']['min_area_um2'] for r in data)
print('summary',summary,flush=True)
(base/'Audit'/('exposed-'+tag+'.json')).write_text(json.dumps(sorted(marked)),'utf8')
(base/'Audit'/('contacts-'+tag+'.json')).write_text(json.dumps(dict(summary=summary,details=data),indent=1),'utf8')
