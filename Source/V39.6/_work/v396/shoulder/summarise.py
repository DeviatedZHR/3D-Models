from pathlib import Path
import numpy as np, json, sys
p=Path(__file__).resolve().parent
a=p.parents[1]/'v395'
for record in sys.argv[1:]:
 data=json.loads((p/(record+'.json')).read_text('utf8'))
 times=list(data['D'])
 out={'interval':[times[0],times[-1]],'n':len(times),'seamPairs':data['seamPairs']}
 B=None
 if 'hold' not in record:
  B0=json.loads((a/'auditB.json').read_text('utf8'))['frames']
  B=np.array([[B0[t]['j'][j]for j in (4,6,0)]for t in times])
 if 'sha256' in data:out['sha256']=data['sha256']
 out['units']='All lengths measured in world mm. Shoulder and elbow errors are relative to matching V38.5 B. Strain reported as max absolute extra length compared with F1, (l+1)/(l0+1), max framewise norm of positive elongation, length edge 842/396/0. Tree indices 0 main hair,1 face,2 left sleeve,3 left cuff,4 left hand & forearm,5 shoulder seam,6 shoulder insignia,8 hood.'
 for tag in 'DE':
  m=list(data[tag].values());X=np.array([k['bones']for k in m]);o=out[tag]={}
  if tag=='D':D=X
  if B is not None:
   er=X-B;o['bone_norm_max']=np.linalg.norm(er,axis=2).max(0).round(4).tolist();o['shoulder_down']=round(float(-er[:,0,2].min()),4)
  o['wristMaxZ']=round(float(X[:,2,2].max()),5);o['pose_delta_peak_vs_D']=np.linalg.norm(X-D,axis=2).max(0).round(6).tolist()
  o['arm_length']=float(np.ptp(np.linalg.norm(X[:,1]-X[:,0],axis=1)))
  for field in ('seamGap','badgeDelta','sleeve','seam','collar','bridge'):o[field]=np.max([k[field]for k in m],0).round(5).tolist()
  for order,key in enumerate(['max_frame_travel','max_second_diff'],start=1):
   derivative=np.linalg.norm(np.diff(X,n=order,axis=0),axis=2)
   o[key]=derivative.max(0).round(5).tolist()
   o[key+'_frame']=[int(times[i+1])for i in derivative.argmax(0)]
  o['hits']={t:k['hits']for t,k in data[tag].items() if k['hits']}
 print(record,json.dumps(out,ensure_ascii=False))
 (p/(record+'_summary.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
