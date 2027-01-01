"""V48 lateral weight transfer and one elbow leading across the torso. Supplemental synthetic stress movement only."""
from pathlib import Path
import sys,numpy as np,subprocess,json,hashlib,shutil
P=Path(__file__).resolve().parent;M=P.parent/'Motion';D=P.parent/'Scratch/Blind/Guide'
(D/'control').mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(M))
from retarget import R,mat
seed=M/'control/both.npz'
q=np.load(seed);names=q['names'].tolist();n=57
p=np.repeat(q['pos'][:1],n,axis=0).astype(float)
r=np.repeat(q['quat'][:1],n,axis=0).astype(float)
def smooth(t):
 t=np.clip(t,0,1);return t**3*(10+t*(-15+6*t))
t=np.linspace(0,1,n)
def pulse(a,b,c,d):return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
weight=pulse(0,.39,.55,.96);lift=pulse(.035,.425,.61,.995);reach=pulse(.20,.546,.575,.866)
def move(k,x,y,z):p[:,names.index(k)]+=np.c_[x,y,z]@mat(k)
def turn(k,x,y,z):
 i=names.index(k);B=R.from_matrix(mat(k));base=R.from_quat(np.roll(r[:,i],-1,axis=-1))
 r[:,i]=np.roll((B.inv()*R.from_rotvec(np.c_[x,y,z])*B*base).as_quat(),1,axis=-1)
z=0*t
move('TORSO-Spine',-.049*weight,.012*weight,-.017*weight)
for k,s in [('FK-Spine',.36),('FK-RibCage',.39),('FK-Chest',.25),('FK-Neck',.35),('FK-Head',.34)]:
 turn(k,.06*s*weight,-.024*s*weight,-.34*s*reach)
move('IK-Wrist.R',-.060*weight,.010*weight,-.011*weight)
move('IK-Wrist.L',-.057*weight-.234*reach,-.232*lift+.034*reach,.276*lift+.098*reach)
move('POLE-UpperArm.L',.072*lift-.12*reach,-.146*lift,-.068*lift)
turn('IK-Wrist.L',-1.29*lift,.36*reach,-.75*reach)
path=D/'control/guide.npz';np.savez_compressed(path,names=names,pos=p,quat=r)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
record=dict(id='guide',label='侧移跨身引导 · 合成压力',frames=n,fps=24,split='supplement',source='Motion/control/both.npz F001',seedSHA256=sha(seed))
(D/'clips.json').write_text(json.dumps([record],ensure_ascii=False),'utf8')
subprocess.run([sys.argv[1],'--factory-startup','-b','-t','5','--disable-autoexec','--python-exit-code','1','-P',str(M/'export.py'),'--','--output',str(D),*sys.argv[2:]],check=True)
a=np.fromfile(D/'guide.bin','<f4').reshape(n,156,7);b=a[:,:,4:]
assert np.isfinite(a).all() and abs(np.linalg.norm(a[:,:,:4],axis=-1)-1).max()<1e-4
u=b[:,39]-b[:,37];v=b[:,41]-b[:,39]
angle=np.rad2deg(np.arccos(np.clip((u*v).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(v,axis=1),-1,1)))
note=dict(hipX_mm=float(np.ptp((b[:,101,0]+b[:,109,0])*.5)*1000),left_wrist_cross_midpoint_mm=float((.5*(b[:,37,0]+b[:,64,0])-b[:,41,0]).max()*1000),peak_elbow_deg=float(angle.max()),ankle_max_mm=float(np.linalg.norm(b[:,[105,113]]-b[0,[105,113]],axis=-1).max()*1000),peak_wrist_mps=float(np.linalg.norm(np.diff(b[:,41],axis=0),axis=-1).max()*24))
assert note['left_wrist_cross_midpoint_mm']>10,note
record.update(sha256=sha(D/'guide.bin'),controlSHA256=sha(path))
print(note)
(P/'guide.json').write_text(json.dumps(dict(**record,statistics=note),ensure_ascii=False,indent=1),'utf8')
shutil.copyfile(D/'guide.bin',P/'guide.bin');shutil.copyfile(path,P/'control/guide.npz')
data=json.loads((P/'clips.json').read_bytes())
(P/'clips.json').write_text(json.dumps([x for x in data if x['id']!='guide']+[record],ensure_ascii=False,indent=1),'utf8')
