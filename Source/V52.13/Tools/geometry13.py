from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core13 import *
def export(sc):
 k=sc['trial'];arm=rigof(sc);bs=arm.pose.bones
 activate(sc,0);vs=[];js=[];out={};tt=[];ee=[];idx=[];first=0
 units=ids(sc);names=sorted(units)
 main=dict(spine='Spine',ribs='RibCage',chest='Chest',neck='Neck',head='Head')
 for a in 'RL':
  for n,b in [('clavicle','Shoulder'),('shoulder','UpperArm_1'),('elbow','Forearm_1'),('wrist','Wrist'),('finger','Finger_Middle1'),('hip','Thigh_1'),('knee','Knee_1'),('ankle','Foot'),('toes','Toes')]:
   main[n+a]=b+'.'+a
 for f in (frames+[171] if k=='U1' else frames):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  js.append([np.array(bs['DEF-'+b].head)*1000 for b in main.values()]);pos=[]
  for j,n in enumerate(names):
   o=units[n].evaluated_get(dg);m=o.data
   world=np.asarray(o.matrix_world)
   p=morph10.coords(m.vertices)@world[:3,:3].T+world[:3,3]*1000
   if not f:
    m.calc_loop_triangles()
    t=np.empty((len(m.loop_triangles),3),dtype='i');m.loop_triangles.foreach_get('vertices',t.ravel())
    ed=units[n].data.edges if len(units[n].data.vertices)==len(p)else m.edges
    edge=np.empty((len(ed),2),'i');ed.foreach_get('vertices',edge.ravel());ee.append(edge+first)
    idx.extend([j]*len(p));tt.append(t+first)
    out[n]=[first,len(p),len(t),bool(o.hide_render)]
    first+=len(p)
   assert len(p)==out[n][1],n
   pos.append(p)
  vs.append(np.concatenate(pos).astype('f'))
 vs=np.stack(vs);js=np.asarray(js)
 if k=='U1':
  np.savez(U/'natural.npz',v=vs[-1],joints=js[-1],names=list(main));vs=vs[:-1];js=js[:-1]
 assert np.isfinite(vs).all()
 print(k,vs.shape,vs.min((0,1)),vs.max((0,1)),[n for n in names if out[n][3]],flush=True)
 np.savez(U/(k+'.npz'),v=vs,f=np.concatenate(tt),edge=np.concatenate(ee),part=idx,ids=names,frames=frames,joints=js,names=list(main),hidden=[out[n][-1]for n in names])
 return dict(parts=out,joints={str(f):{u:np.round(a,4).tolist()for u,a in zip(main,j)}for f,j in zip(frames,js)})
rr.load(D/args[0])
keys={sc['trial']:export(sc)for sc in B.scenes}
rr.dump(D/'Audit/joints.json',keys)
