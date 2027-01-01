import numpy as np
from pathlib import Path
D=np.load(Path(__file__).parent/'smoother.npz');rig=np.load(Path(__file__).parents[1]/'Tools/rig.npz')
for s in 'LR':
 H=D['H'+s];K=D['K'+s];goal=D['goal'+s];Q=D['foot'+s]
 a,b=np.linalg.norm(np.diff(rig['leg'+s][:3],axis=0),axis=1)
 q=np.degrees(np.arccos(np.clip((np.linalg.norm(H-goal,axis=1)**2-a*a-b*b)/(2*a*b),-1.,1.)))
 toe=np.einsum('ijk,k->ij',Q,rig['leg'+s][3]-rig['leg'+s][2])+goal
 foot=rig['sole'+s]@Q.transpose(0,2,1)+goal[:,None,:]
 z=foot[:,:,2]*1000;sel=(z[1:]<=2)&(z[:-1]<=2)
 slip=(np.linalg.norm(np.diff(foot[:,:,:2],axis=0),axis=2)[sel]*1000).max()
 def peak(x,off=2):return round(np.max(abs(x)),3),np.argmax(abs(x))+360+off
 def dv(x):return np.linalg.norm(np.diff(x,2,axis=0),axis=1)*1000
 print(s,'max q/dq/ddq',peak(q,0),peak(np.diff(q),1),peak(np.diff(q,2)),'dv toe/foot/knee',peak(dv(toe)),peak(dv(goal)),peak(dv(K)),'slip',round(slip,4),'lo',round(z.min(),5),'zmax',round(z.min(1).max(),2))
 if s=='L':
  for j in range(58,67):print(j+360,*np.round([q[j],z[j].min(),(goal[j,1]-goal[j-1,1])*1000,dv(toe)[j-2]],2))
print('airborne',(np.minimum(D['flightL'],D['flightR'])>1e-8).sum())
z=D['root'][:,2]*1000
print('root dv',peak(np.diff(z,2)))
