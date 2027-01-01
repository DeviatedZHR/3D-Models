from pathlib import Path
root=Path(__file__).resolve().parent
exec((root.parents[1]/'v395'/'common.py').read_text())
s=load(root.parents[1]/'v395'/'approved.blend');r=s.objects['RIG_FEMEND'];B=r.pose.bones
hands=[sel('手掌与前臂.'+ss)for ss in 'LR'];legs=[sel('双腿 ·'),sel('35 · 安全')];O=hands+legs+[sel('31 · '+n)for n in ['挂颈内裙','侧裙','钴蓝']]
at(1000)
for o in O:print(o.name, np.array(o.matrix_world).round(4),len(P(o)),flush=True)
for i,h in enumerate('LR'):
 W=B['Wrist.'+h];H=P(hands[i]);q=(H-np.array(W.head)*1000)@np.array(W.matrix)[:3,:3]
 print(h,'bounds',q.min(0),q.max(0),'distribution',np.percentile(q[:,1],[1,5,10,25,50,75,90,99]),flush=True)
 for k in ['FK-Finger_Index1','FK-Finger_Index2','FK-Finger_Ring2','FK-Finger_Thumb2','IK-Wrist']:
  b=B[k+'.'+h];print(k,list(np.round(np.array(b.rotation_quaternion),4)),np.array(b.matrix)[:3,:3].round(3),flush=True)
d={str(i):tris(o)for i,o in enumerate(O)}
for f in [710,801,805,815,843,880,896,900,905,910,915,920,925,930,935,940,950,960,975,990,1000,1015,1030,1045,1055,1060,1065,1070,1075,1079,1081,1084,1088,1090,1114,1140,1160,1190,1200]:
 s.frame_set(f)
 np.savez(root/f'x{f}.npz',**{str(i):P(o).astype('f')for i,o in enumerate(O)}, **{k:np.array(b.matrix)for k,b in B.items()if k.startswith(('FK-Finger','Finger_','Wrist','Thigh','IK-Wrist','Forearm','Shin','Knee'))},**{'f'+k:f for k,f in d.items()})
print('ok',flush=True)
