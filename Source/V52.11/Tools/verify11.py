from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core11 import *
def export(sc):
 k=sc['trial'];arm=rigof(sc);bs=arm.pose.bones
 activate(sc,0);vs=[];js=[];out={};tt=[];idx=[];first=0
 units=ids(sc);names=sorted(units)
 main=dict(spine='Spine',ribs='RibCage',chest='Chest',neck='Neck',head='Head')
 for a in 'RL':
  for n,b in [('clavicle','Shoulder'),('shoulder','UpperArm_1'),('elbow','Forearm_1'),('wrist','Wrist'),('finger','Finger_Middle1'),('hip','Thigh_1'),('knee','Knee_1'),('ankle','Foot'),('toes','Toes')]:
   main[n+a]=b+'.'+a
 for f in frames:
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  js.append([np.array(bs['DEF-'+b].head)*1000 for b in main.values()]);pos=[]
  for j,n in enumerate(names):
   o=units[n].evaluated_get(dg);m=o.data
   world=np.asarray(o.matrix_world)
   p=morph10.coords(m.vertices)@world[:3,:3].T+world[:3,3]*1000
   if not f:
    m.calc_loop_triangles()
    t=np.empty((len(m.loop_triangles),3),dtype='i');m.loop_triangles.foreach_get('vertices',t.ravel())
    idx.extend([j]*len(p));tt.append(t+first)
    out[n]=[first,len(p),len(t),bool(o.hide_render)]
    first+=len(p)
   assert len(p)==out[n][1],n
   pos.append(p)
  vs.append(np.concatenate(pos).astype('f'))
 vs=np.stack(vs);js=np.asarray(js)
 assert np.isfinite(vs).all()
 print(k,vs.shape,vs.min((0,1)),vs.max((0,1)),[n for n in names if out[n][3]],flush=True)
 data=np.load(U/(k+'.npz'))
 diff=float(np.max(abs(data['v']-vs)))
 assert diff<=.0005 and np.array_equal(data['f'],np.concatenate(tt))and np.allclose(data['joints'],js,rtol=0,atol=.0001)
 return diff
result={}
for fn,models in [('Temp/t3.blend',['B1','B2']),('Blender/V52.11-基石少女.blend',keys)]:
 rr.load(D/fn)
 result[fn]={s['trial']:export(s)for s in B.scenes if s['trial'] in models}
for n in ['A0','A3','refsD','refsX']:
 d=np.load(D.parent/'V52.10/Temp'/(n+'.npz'));q=np.load(U/(n+'.npz'))
 assert all(np.array_equal(d[a],q[a]) for a in ['v','f','joints','frames'])
 result[n]='Exact source geometry verified for cached lighting, clay and pose views'
rr.dump(D/'Audit/studio_checks.json',result);print(result)
