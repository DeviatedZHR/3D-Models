"""Separate transfer test. In memory only. Front crossing based on F130, with added inward rotation."""
import sys,os
from pathlib import Path
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).parent))
from core533 import *
from mathutils import Matrix
import hits533 as hit,stretch533 as st
rr.load(P)
alternate='elbow' in args
top,low=(0.,32.) if alternate else (8.,13.)
which='elbow' if alternate else 'cross'
for nm,ab in dict(across='0938/0939',cuffs='0941/0942',armACuffB='0938/0942',armBCuffA='0939/0941',handL='0941/0972',handR='0942/0972').items():
 if ab not in hit.parts.values() and '/'.join(ab.split('/')[::-1]) not in hit.parts.values():hit.parts[nm]=ab
src=dict(np.load(U/'S0.npz'));edges=st.groups(src,True)[0]['skinShoulder']
other=dict(np.load(U/'S1.npz'));edges=edges[st.length(other['v'][1,edges[:,0]]-other['v'][1,edges[:,1]])>2]
out={'tests':{},'parts':hit.parts}
for sc in B.scenes:
 activate(sc,130);k=sc['trial'];units=ids(sc);arm=rigof(sc);b=arm.pose.bones;d=dict(np.load(U/(k+'.npz')));names=sorted(units)
 p0=d['v'][1];ini=st.length(p0[edges[:,0]]-p0[edges[:,1]])
 m0={n.name:n.matrix.copy() for n in b};out['tests'][k]=[]
 for j in range(11):
  for bone,ang in [('UpperArm_1',top),('Forearm_1',low)]:
   for a,g in [('R',1),('L',-1)]:
    n='DEF-'+bone+'.'+a;o=b[n];h=o.head.copy()
    if bone=='UpperArm_1':o.matrix=m0[n]
    base=m0[n] if bone=='UpperArm_1' else b[o.parent.name].matrix@m0[o.parent.name].inverted()@m0[n]
    h=base.translation
    o.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(g*ang*j/10),4,'Z')@Matrix.Translation(-h)@base
   C.view_layer.update()
  dg=C.evaluated_depsgraph_get()
  pts=[];fs=[];start=0
  for n in names:
   o=units[n].evaluated_get(dg);m=o.data;mat=np.asarray(o.matrix_world)
   q=morph10.coords(m.vertices)@mat[:3,:3].T+mat[:3,3]*1000
   m.calc_loop_triangles();f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
   pts.append(q);fs.append(f+start);start+=len(q)
  p=np.vstack(pts).astype('f');f=np.vstack(fs)
  if j==0:print('baseline error',abs(p-d['v'][7]).max(),flush=True);assert abs(p-d['v'][7]).max()<.002
  strain=st.length(p[edges[:,0]]-p[edges[:,1]])/ini
  xs=[float(b['DEF-Wrist.'+a].head.x*1000)for a in 'RL']
  hits=hit.sample(p,hit.faces(d,f));info=dict(sample=j,upper_deg=round(top*j/10,2),extra_forearm_deg=round(low*j/10,2),wristX=[round(x,3) for x in xs],peak=round(float(strain.max()),4),high=int((strain>2).sum()),contacts={n:x for n,x in hits.items() if x})
  print(k,info,flush=True);out['tests'][k].append(info)
  np.savez(U/f'{which}{k}_{j}.npz',v=p,f=f)
(D/f'Audit/{which}532.json').write_text(json.dumps(out,indent=2),'utf8')
