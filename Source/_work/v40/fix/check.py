"""Test projected candidates, avoid introducing any new collisions with skin, lining and seat."""
from pathlib import Path
import sys,bpy,json,time,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:];src=args[0];mode=args[1];ts=time.perf_counter()
a=np.load(p/'input.npz');N=a['N'];n=N[15];X=a['X'][1:];F=[a['F'+str(k)].tolist()for k in range(22)]
D=np.load(p/(src+'.npy'));T=a['T']
def sl(k):return slice(N[k],N[k+1])
def tree(x,f):return BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)
def added(k,t,r):return X[t,sl(k)]+D[t,sl(k)]*r
def jointree(t,ids):
 V=np.concatenate([X[t,sl(i)] for i in ids]);tris=[];base=0
 for i in ids:
  tris.append(np.array(F[i])+base);base+=N[i+1]-N[i]
 return tree(V,np.vstack(tris).tolist())
def quick(t,r,arms,body):
 P={k:tree(added(k,t,r),F[k])for k in [6,7,8,14,0,1,2,3,4,5]}
 s=[6,7,8]
 hits=lambda g,h:sum(len(P[i].overlap(P[j]))for i in g for j in h)
 return [sum(len(o.overlap(P[j]))for j in s) for o in arms]+[hits([0,1],s),hits([2,3],s),hits([4,5],s),sum(len(P[i].overlap(body)) for i in s+[14]),sum(len(P[i].overlap(body))for i in range(6)),sum(len(o.overlap(P[14]))for o in arms),hits([2],[4])+hits([3],[5])]
if mode=='quick':
 for f in [750,783,844,905,915,928,955,1000,1058,1065,1070,1079,1082,1085,1088,1115,1130,1166,1192,1225]:
  t=f-701;arm=[tree(X[t,sl(k)],F[k])for k in (15,16)];body=jointree(t,[17,18])
  print(f,quick(t,0,arm,body),quick(t,1,arm,body),round(float(np.linalg.norm(D[t],axis=-1).max()),2),flush=True)
else:
 bpy.ops.wm.open_mainfile(filepath=str(p.parents[2]/'基石少女-V39.6-分层接触.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith('01'))
 s.frame_set(944);o=next(q for q in s.objects if q.name.startswith('38 · 座垫')).evaluated_get(bpy.context.evaluated_depsgraph_get())
 seat=tree(np.array([o.matrix_world@v.co for v in o.data.vertices])*1000.,[list(f.vertices)for f in o.data.loop_triangles])
 bodyset=[17,18,20,21];V=X[:,N[17]:N[22]]
 tri=np.vstack([a['F%d'%k]+N[k]-N[17]for k in bodyset]).tolist()
 def touched(arr,k,r,t):
  x=added(k,t,r)
  y=tree(x,F[k]);return bool(arr.overlap(y))or (k in [6,7,8,14]and x[:,2].min()<620. and bool(seat.overlap(y)))
 regions=[[6,7,8,14],[0,1,2,3,4,5]];mask=np.ones((len(T),2));notes=[]
 for sweep in range(3):
  tests=0
  for i,f in enumerate(T):
   p0=None
   for h,ids in enumerate(regions):
    if sweep and mask[i,h]==prior[i,h]or mask[i,h]<.001:continue
    if p0 is None:p0=tree(V[i],tri)
    for k in ids:
     if not touched(p0,k,mask[i,h],i):continue
     for r in [.9,.8,.7,.6,.5,.4,.3,.2,.1,.0]:
      if not touched(p0,k,mask[i,h]*r,i):break
     mask[i,h]*=r;notes.append([int(f),k,round(mask[i,h],3)]);tests+=1
   if i%100==0:print('guard',i,tests,round(time.perf_counter()-ts,2),flush=True)
  if not tests:break
  prior=mask.copy()
  for h in (0,1):
   for i in np.where(prior[:,h]<1)[0]:
    b=np.clip(abs(np.arange(len(T))-i)/4.,0.,1.);mask[:,h]=np.minimum(mask[:,h],prior[i,h]+(1.-prior[i,h])*b*b*(3.-2*b))
 print('end',len(notes),[x for x in notes if x[0] in [915,928,1058,1065,1079,1088,1192]],np.percentile(mask,[0,10,50,80],axis=0),flush=True)
 (p/(src+'_guard.json')).write_text(json.dumps(dict(events=notes,mask=mask.tolist()),indent=1))
 np.save(p/(src+'_mask.npy'),mask)

