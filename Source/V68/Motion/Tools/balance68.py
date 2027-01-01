"""V68 static support and continuity audit. No writes to the input tracks."""
from pathlib import Path
import numpy as np, json
from scipy.spatial import ConvexHull
here=Path(__file__).resolve().parents[1]
root=here.parents[1]
def read(f):return json.loads(f.read_bytes())
parts=read(root/'V62/Temp/parts-X1.json')
soles=[np.arange(i,j) for name,i,j,*_ in parts if name in ('K2 / 0962.001','K2 / 0964.001')]
rig=np.load(root/'V58/Tools/rig.npz')
def norm(x):return np.linalg.norm(x,axis=-1)
def angle(v):return np.degrees(np.arctan2(-v[:,1],v[:,2]))
def theta(u,v):return np.degrees(np.arctan2(norm(np.cross(u,v)),np.sum(u*v,axis=-1)))
def span(v):return [round(float(np.min(v)),4),round(float(np.max(v)),4)]
def speed(v):return round(float(np.max(norm(np.diff(v,axis=0))*24)),5)
def step(v):return round(float(np.max(np.abs(np.diff(v)))),5)
def check(k):
 joints=read(here/f'Audit/joints68-{k}.json')
 b={name[4:]:np.asarray([x[name]for x in joints])for name in joints[0]}
 p=np.load(here/f'Temp/takes-{k}.npy',mmap_mode='r')
 assert len(joints)==len(p)
 sole=p[0,np.concatenate(soles)].astype(float)
 pts=sole[sole[:,2]<.004,:2]
 hull=ConvexHull(pts).equations
 head=b['Head'];neck=b['Neck'];spine=b['Spine']
 torso=neck-spine;nod=head-neck
 forward=angle(torso)-angle(torso)[0]
 flex=angle(nod)-angle(nod)[0]-forward
 peak=int(forward.argmax())
 result=dict(frame_count=len(p),peak_lean_frame=peak,
  pitch_deg_from_start=span(forward),pitch_max_step_deg=step(forward),
  neck_relative_yz_deg=span(flex),neck_max_step_deg=step(flex),
  head_mps=speed(head),neck_mps=speed(neck),head_neck_span_mm=span(1000*norm(nod)),
  spine_z_mm=span(1000*spine[:,2]),
  both_knees_distance_mm=span(1000*norm(b['Knee_1.L']-b['Knee_1.R'])),legs={})
 hips=.5*(b['Thigh_1.L']+b['Thigh_1.R'])
 trunk=.50*(spine+neck)
 proxy=.16*hips+.33*trunk+.08*head
 for side,sg in [('L',1),('R',-1)]:
  sideBone=lambda key:b[key+'.'+side]
  hip,knee=sideBone('Thigh_1'),sideBone('Knee_1')
  # Anchored ankle goals in V64 support; tiny differences from live X2
  # are checked against the fitted shank length over the whole sequence.
  ankle=rig['leg'+side][2]+np.array([-.005*sg,-.013*sg,0])
  thigh=knee-hip;shin=ankle-knee
  r=theta(thigh,shin)
  a=(knee[:,2]-hip[:,2])/(ankle[2]-hip[:,2])
  anterior=hip[:,1]+a*(ankle[1]-hip[:,1])-knee[:,1]
  result['legs'][side]=dict(knee_flex_deg=span(r),knee_max_step_deg=step(r),knee_mps=speed(knee),knee_forward_of_chord_mm=span(1000*anterior),
   thigh_mm=span(norm(thigh)*1000),shin_to_anchor_mm=span(norm(shin)*1000))
  proxy+=.10*(hip+.43*thigh)+.05*(knee+.43*shin)+.015*ankle+.05*(sideBone('Shoulder')*.52+sideBone('Wrist')*.48)
 def margin(x):return -np.max(x[:,:2]@hull[:,:2].T+hull[:,2],axis=1)*1000
 m=margin(proxy)
 result.update(proxy_margin_mm=span(m),proxy_outside_count=int((m<0).sum()),proxy_worst_frame=int(m.argmin()),
  proxy_peak_lean_margin_mm=round(float(m[peak]),4),
  proxy_margin_lower_mm=span(margin(proxy-.08*(trunk-hips))),
  proxy_margin_upper_mm=span(margin(proxy+.08*(trunk-hips))),
  proxy_peak_lean_xy_mm=(proxy[peak,:2]*1000).round(3).tolist(),
  support_points=len(pts),proxy_mps=speed(proxy))
 return result
out={k:check(k)for k in ('bend','cross','reach','talk')}
(here/'Audit/balance68.json').write_text(json.dumps(dict(samples=out,method='24 Hz. Proxy position at hips/trunk/head/both arms/thighs/shanks/feet weighted 16/33/8/10/20/10/3 percent. Support polygon uses sole points below 4 mm. Uncertainty variants transfer 8% of total mass between hips and trunk. Visual heuristic, not measured mass, force, ZMP or dynamic stability.'),indent=2),'utf8')
for k,x in out.items():
 print(k,'knee',[z['knee_flex_deg']for z in x['legs'].values()],'neck',x['neck_relative_yz_deg'],'min margins',x['proxy_margin_mm'][0],x['proxy_margin_upper_mm'][0],x['proxy_margin_lower_mm'][0])
print(json.dumps(out['reach']))
