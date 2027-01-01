from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones;at(1000)
H=sel('手掌与前臂.R')
q=runpy.run_path(str(root/'final.py'));at(1000)
def sample():
 print([(k,np.array(B[k+'.R'].head).round(4).tolist(),np.array(B[k+'.R'].rotation_quaternion).round(4).tolist(),[t.name for t in B[k+'.R'].constraints])for k in ['FK-Finger_Index1','FK-Finger_Index3','Finger_Index3','DEF-Finger_Index3','FK-Finger_Thumb2']],flush=True)
 W=B['Wrist.R'];A=np.array(W.matrix);x=P(H);l=(x-A[:3,3]*1000)@A[:3,:3]
 print('tip',np.round(np.percentile(x[(l[:,1]>110)], [0,25,50],axis=0),1),'FK',W.head[:],flush=True)
 print([(k.name,k.get('FK',None))for k in B if 'Index' in k.name and len(k.keys())],flush=True)
sample()
q['apply'](s,701,1276,root/'test.npz');at(1000);sample()
for key in ['Finger_Index1.R','FK-Finger_Index1.R','Finger_Index_ClechController.R']:
 b=B[key];print(key,[(k.name,k.type,k.influence)for k in b.constraints],flush=True)
print('all drivers',[f.data_path for f in r.animation_data.drivers if 'FK-Finger_Index' in f.data_path])

