from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
for module in ['mesh','stance','takes','xpbd','rig_physics']:exec(tool(module))
order,clips=perform(args[3:])
print('order',order,flush=True)
def unit(v):return v/max(1e-8,np.linalg.norm(v))
def angle(a,b):return float(np.degrees(np.arccos(np.clip(np.dot(unit(a),unit(b)),-1.,1.))))
def bone(n):
 return np.array(carrier.matrix_world.inverted()@ks.matrix_world@ks.pose.bones['DEF-'+n].head)
def capture():
 rows={}
 for k in 'LR':
  a,b,c=[bone(n+'.'+k)for n in ('Thigh_1','Knee_1','Foot')]
  d,e,f=[bone(n+'.'+k)for n in ('UpperArm_1','Forearm_1','Wrist')]
  rows[k]=dict(knee=angle(b-a,c-b),elbow=angle(e-d,f-e),wrist_xyz=(f*1e3).round(2).tolist(),knee_x=round(float(b[0])*1e3,2),knee_front=round(float((a[1]+c[1])*.5-b[1])*1e3,2),elbow_front=round(float((f[1]+d[1])*.5-e[1])*1e3,2))
 return rows
out={}
for name,row in zip(args[3:],order):
 records={};d=np.load(base/'Tools'/(name+'.npz'));n=len(d['yaw'])
 ix={0,n-1,*range(0,n,6)}
 for side in 'LR':
  for key in ('swing','flex','flight'):
   ix.update([int(d[key+side].argmax()),int(d[key+side].argmin())])
 for i in sorted(ix):
  s.frame_set(row['start']+i);records[i]=capture()
 print(name,len(records),flush=True)
 out[name]=records
 (base/'Audit/b57-pose.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
