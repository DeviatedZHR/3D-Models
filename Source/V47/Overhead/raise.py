from pathlib import Path
import sys,numpy as np,os,json,subprocess
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
M=P.parent/'Motion'
sys.path.insert(0,str(M))
from retarget import mat,R
(P/'control').mkdir(exist_ok=True)
n=57
q=np.load(M/'control'/'both.npz');names=q['names'].tolist()
p=np.repeat(q['pos'][:1],n,axis=0).astype(float)
r=np.repeat(q['quat'][:1],n,axis=0).astype(float)
def ease(t):
 t=np.clip(t,0,1);return t**3*(10+t*(-15+6*t))
u=ease((1-abs(np.linspace(-1,1,n)))/.88)
a=2.7*u
for s,k in zip('LR',[1,-1]):
 shift=np.c_[k*(.028*u+.148*np.sin(np.pi*u)),.115*(1-np.cos(a))-.425*np.sin(a),.425*(1-np.cos(a))+.115*np.sin(a)]
 p[:,names.index('IK-Wrist.'+s)]+=shift@mat('IK-Wrist.'+s)
 p[:,names.index('POLE-UpperArm.'+s)]+=(shift*.58+np.c_[.34*k*u,.44*u,.09*u])@mat('POLE-UpperArm.'+s)
 j=names.index('IK-Wrist.'+s);base=R.from_quat(np.roll(r[:,j],-1,axis=-1));T=R.from_matrix(mat('IK-Wrist.'+s))
 A=R.from_rotvec(np.c_[-a,a*0,a*0])
 r[:,j]=np.roll((T.inv()*A*T*base).as_quat(),1,axis=-1)
np.savez_compressed(P/'control/overhead.npz',names=names,pos=p,quat=r)
(P/'clips.json').write_text(json.dumps([dict(id='overhead',fps=24,frames=n,split='supplement')]),'utf8')
subprocess.run([sys.argv[1],'--factory-startup','-b','--disable-autoexec','--python-exit-code','1','-P',str(M/'export.py'),'--','--output',str(P)],check=True)
x=np.fromfile(P/'overhead.bin','<f4').reshape(-1,156,7)
print(x[n//2,[5,37,39,41,45,64,66,68,72],4:])

