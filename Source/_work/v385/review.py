from pathlib import Path
import json,numpy as np
p=Path(__file__).resolve().parent
def load(n):return json.loads((p/(n+'.json')).read_text('utf-8-sig'))
a=load('qaFinal');D=a['results'];C=load('shoe_studio2');B=load('shoe_B')
r={'evaluated':len(D),'full_sequence':list(map(int,D))==list(range(701,1277)),'channels':['IK-Wrist.L','IK-Wrist.R','FK-Head','TORSO-Spine','IK-Foot.L','IK-Foot.R']}
for key in ('coverage','pairs'):
 r[key+'_nonzero']={f:{k:n for k,n in item[key].items()if n}for f,item in D.items()if any(item[key].values())}
r['identity']={k:a[k]for k in ['same_pmx','bones','armature_on']}
r['separate_actions']=len(load('actions'))
r['max_rotation_step_deg']=[max((round(z['rot_deg'][i],3),int(t))for t,z in D.items()if z.get('rot_deg'))for i in range(6)]
r['rigidity_residual_mm']={a['names'][j]:max(z['rigid_'+str(j)]for z in D.values())for j in (9,10)}
r['foot']={}
for h in 'LR':
 both=np.array([(i[1],j[1])for i,j in zip(B[h]['step_each'],C[h]['step_each'])if i[1]!=None and j[1]!=None])
 r['foot'][h]=dict(common_pairs=len(both),common_BC_mm=np.mean(both,0).round(4).tolist(),min_z_BC_mm=[S[h]['min_mm']for S in (B,C)],C_all=C[h]['all_contact'],C_flat=C[h]['flat'])
r['max_head_frame']=max((round(z['rot_deg'][2],3),f)for f,z in D.items()if 'rot_deg'in z)
H=load('hairTrace');r['hair_peak_mm']={k:max(group['max_mm_per_frame'])for k,group in H['groups'].items()}
r['zones']=len(H['zones']);r['wing_mm']=load('wing/wing_diagnostics')['summary']['peak_mm'];r['skirt_mm']=load('sk/cache')['summary']['max_restspace_mm'];r['contact_limit']=load('cuff')
r['travel_m']=round(float(np.linalg.norm(np.diff(np.array(C['hip_midpoint_first_last_mm'])[:,:2],axis=0)))*.001,4)
print(str(r)[:720])
(p/'validation.json').write_text(json.dumps(r,indent=1,ensure_ascii=False),'utf8')
assert r['full_sequence']and a['same_pmx']and a['armature_on']==31 and r['separate_actions']==46