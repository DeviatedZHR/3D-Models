"""Aggregate evaluated geometry results. One row for each integer frame."""
from pathlib import Path
import json,numpy as np,hashlib
p=Path(__file__).resolve().parent
def get(f):return json.loads((p/f).read_text('utf8'))
A={k:get('runtime_'+k+'.json')for k in 'EBC'}
def framepack(v):
 return {n:np.array([r[n]for r in v])for n in v[0]}
def pack(d,u=701,w=1276):return framepack([d['frames'][str(k)] for k in range(u,w+1)])
D={k:pack(x)for k,x in A.items()};D['H']=pack(A['B'],1301,1397)
spans={'all':[701,1276],'wave':[719,784],'bow':[813,883],'sit':[900,958],'support':[965,1021],'rise':[1029,1075],'walk':[1092,1246],'release':[1079,1088]}
def norm(x):return np.linalg.norm(x,axis=-1)
def pos(g):
 X=g['J']
 angle=X[:,5]-X[:,4]
 lean=np.degrees(np.arctan2(norm(angle[:,:2]),angle[:,2]))
 return {'L_wrist_above_shoulder_mm':float(np.max(X[:,0,2]-X[:,8,2])),'trunk_deg':float(np.max(lean)),'mean_wrist_span_world_X_mm':float(abs(X[:,0,0]-X[:,1,0]).mean()),'spine_travel_mm':float(norm(X[-1,4,:2]-X[0,4,:2]))}
def stats(d):
 n=len(d['shoe'])
 return {'frames':n,'shoe_min_mm':d['shoe'].min(0).tolist(),'shoe_below_0.1mm':(d['shoe']<-.1).sum(0).tolist(),'self_frames':int(np.count_nonzero(d['palms'])),'hand_leg_liner_sock_frames':(d['body']>0).sum(0).tolist(),'panel_wrist15mm_frames':(d['z15']>0).sum(0).tolist(),'panel_all_forearm_frames':(d['pan'].sum(2)>0).sum(0).tolist(),'cuff_frames':(d['cuff']>0).sum(0).tolist(),'sleeve_frames':(d['long']>0).sum(0).tolist(),**pos(d)}
def clip(d,a,b):return {k:j[a-701:b-700] for k,j in d.items()}
def joint_err(a,b):
 d=norm(a-b)
 return {'max_mm':float(d.max()),'mean_mm':float(d.mean()),'joint_peak_mm':d.max(0).tolist(),'joint_peak_frame_offset':d.argmax(0).tolist()}
M=np.load(p/'hold.npz')
y=M['mat'][:,:,:3,3][:,[M['names'].tolist().index('DEF-'+n)for n in A['B']['markers']]]*1.e3
Q={k:{s:stats(clip(d,*v)) for s,v in spans.items()} if k!='H' else {'all':stats(d)}for k,d in D.items()}
angles={'EB':joint_err(D['E']['J'],D['B']['J']),'BC':joint_err(D['B']['J'],D['C']['J']),'H':joint_err(y,D['H']['J'])}
def diff(s):
 a=get(s);m=np.array([f['max']for f in a['frames'].values()]);v=np.array([f['mean']for f in a['frames'].values()]);i,j=np.unravel_index(m.argmax(),m.shape)
 return {'vertices':int(sum(a['nv'])),'frames':len(m),'peak_mm':float(m[i,j]),'part':a['id'][j],'peak_frame':701+int(i),'mean_mm':float(v.mean()),'over_1mm':int((m.max(1)>1.).sum()),'gt_per_part':{k:float(v)for k,v in zip(a['id'],m.max(0)) if v>.02}}
G={'sha256':{k:v['sha256']for k,v in A.items()},'joint_names':A['B']['markers'],'spans':spans,'contact':Q,'joints':angles,'BC_vertex':diff('pointcheck.json')}
if (p/'pointclean.json').is_file():G['disconnect']=diff('pointclean.json')
(p/'movement.json').write_text(json.dumps(G,indent=1),'utf8')
print('max joints',[(k,j['max_mm'])for k,j in angles.items()])
for k in ['E','B','C']:
 print(k,Q[k]['walk']['panel_wrist15mm_frames'],Q[k]['all']['sleeve_frames'])
print('H',Q['H'])
if G.get('disconnect'):print(G['disconnect']['peak_mm'])

