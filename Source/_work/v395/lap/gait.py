"""Measure evaluated sole geometry and toe/heel contacts on the production rig.
Report every sample; foot drift is measured between homologous selected sole
vertices whenever both samples are within 3 mm of the reference ground plane.
"""
from pathlib import Path
import bpy,json,numpy as np,sys
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/(args[0]+'.blend')),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
rig=s.objects['RIG_FEMEND']
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
feet=[sel('31 · 皮鞋.'+h+' · 鞋底') for h in 'LR']
X={};Q={};actual=[];N=['IK-Wrist.L','IK-Wrist.R','FK-Head','TORSO-Spine']
import runpy
if len(args)>1: runpy.run_path(str(path/'patch.py'))['apply'](s)
spans={'walk':[1102,1246]}
f0,f1=spans['walk']
for f in range(f0,f1+1):
 s.frame_set(f)
 X[f]=[P(o)for o in feet]
 Q[f]=[list(rig.pose.bones[n].rotation_quaternion) for n in N]
 actual.append([list(rig.pose.bones['Thigh.'+h].head)for h in 'LR'])
 if f%35==0:print(f,flush=True)
report=dict(source=args[0],frames=[f0,f1],units='mm',fps=24,heel_to_toe=True)
report['hip_midpoint_first_last_mm']=np.round(np.mean(np.array(actual)[[0,-1]],axis=1)*1000,3).tolist()
report['definitions']={'ground_mm':0,'pair':'max displacement XY over homologous sole vertices within ±3mm of z=0 at both frames; heel/toe rolls included, not a locked joint proxy','support':'tighter flat-contact test, at least 90mm longitudinal shoe span below 3 mm and above -3 mm at the two frames; median XY step of homologous vertices','frame_number':'zero-based motion offset plus first scene frame'}
for j,ss in enumerate(['L','R']):
 d=[];allpts=np.stack([X[f][j]for f in range(f0,f1+1)]);mins=allpts[:,:,2].min(axis=1)
 for a,b in zip(allpts[:-1],allpts[1:]):
  mask=(np.abs(a[:,2])<=3.)&(np.abs(b[:,2])<=3.)
  pts=a[mask,:2];dv=np.linalg.norm((a-b)[mask,:2],axis=-1)
  d.append([float(dv.max()),float(np.median(dv)) if np.linalg.norm(np.ptp(pts,axis=0))>=90 else None]if len(dv)else [None,None])
 def tab(j):
  vals=np.array([(f0+i+1,s[j])for i,s in enumerate(d)if s[j] is not None])
  if len(vals)==0:return None
  return dict(count=len(vals),avg=round(float(np.mean(vals[:,1])),4),peak=round(float(np.max(vals[:,1])),4),peak_to=int(vals[np.argmax(vals[:,1]),0]),p95=round(float(np.percentile(vals[:,1],95)),4))
 report[ss]=dict(min_mm=round(float(mins.min()),3),min_f=f0+int(np.argmin(mins)),below_minus1=int(sum(mins< -1)),max_mm=round(float(mins.max()),3),all_contact=tab(0),flat=tab(1),min_each=mins.round(3).tolist(),step_each=d)
 print(ss,{k:v for k,v in report[ss].items()if not k.endswith('each')},flush=True)
report['max_rotation_per_frame_degrees']={}
for j,k in enumerate(N):
 q=np.stack(list(Q.values()))[:,j]
 d=np.degrees(2*np.arccos(np.clip(abs((q[1:]*q[:-1]).sum(axis=1)),0,1)))
 report['max_rotation_per_frame_degrees'][k]=round(float(d.max()),3)
(path/('shoe_'+args[0]+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

