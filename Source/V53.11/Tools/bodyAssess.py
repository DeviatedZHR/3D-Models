from pathlib import Path
import sys,numpy as np
sys.path.insert(0,'V53.5/Tools')
import kit535 as k
s=np.load('V53.10/Temp/X1.npy',mmap_mode='r')
w=s[:,94683:94683+12003].astype(float)
u=s[:,94683+12003:].astype(float)
t=k.T
x,y,z=w[0].T
d=np.load('V53.10/Temp/poseX.npz')
J=d['joints'].astype(float)
a,b,c=J[160,19:22]
unit=lambda v:v/np.linalg.norm(v)
fold=lambda G:np.stack(([1,0,0],unit(unit(G[0]-G[1])+unit(G[2]-G[1])),unit(unit(G[0]-G[1])-unit(G[2]-G[1]))),axis=1)
axes=lambda f:(w[f]-J[f,20])@fold(J[f,19:22])

def qhit(v,tt,x,y):
 a,b,c=v[tt].transpose(1,0,2);b=b-a;c=c-a
 den=b[:,0]*c[:,1]-b[:,1]*c[:,0];den[abs(den)<1.e-9]=np.nan
 al=((x-a[:,0])*c[:,1]-(y-a[:,1])*c[:,0])/den
 be=((y-a[:,1])*b[:,0]-(x-a[:,0])*b[:,1])/den
 ii=(al>=-1e-8)&(be>=-1e-8)&(al+be<=1+1e-8)
 return (a[:,2]+al*b[:,2]+be*c[:,2])[ii],(rest[tt[ii],2].mean(1))
knees=t[(w[0,t,2].min(1)>400)&(w[0,t,2].max(1)<710)]
def measure(p,f):
 v=(p-J[f,20])@fold(J[f,19:22])
 line=[]
 for d in (45,50,55,60,65,70,75):
  u,q=qhit(v,knees,0,d)
  a=u[(q<563)&(u>-55)&(u<55)];b=u[(q>=563)&(u>-55)&(u<55)]
  line.append(b.min()-a.max()if len(b)and len(a)else np.nan)
 return np.round(line,2)
def root(p,tt):
 for x in [30,45,60,76]:
  L=[]
  for y in [-105,-85,-74,-65,-54,-44,-34,-24,-10,0,15]:
   g,z=qhit(p-J[160,19]*np.array([0,1,1]),tt,x,y)
   L.append(round(g.min(),1)if len(g)else None)
  print(x,L)

from pathlib import Path
from hashlib import sha256
import json
P=Path('V53.11');U=P/'Temp';A=P/'Audit'
run=sys.argv[-1]
candidate=np.load(U/('bodyTest'+run+'.npz'))
checks=json.loads((U/('bodyTest'+run+'.json')).read_text('utf8'))
ref=d['v'];slot=d['part'];xf=d['f'];xr=ref[0]
xref=xf[(slot[xf]==9).all(1)&(xr[xf,2].min(1)>400)&(xr[xf,2].max(1)<710)]
def pts(v,tt,xx,yy):
 a,b=qhit(v,tt,xx,yy)
 p=a[(b<563)&(a>-55)&(a<45)];q=a[(b>=563)&(a>-55)&(a<45)]
 return round(float(q.min()-p.max()),4) if len(q) and len(p) else None
def shaft(p,f,side,src=False):
 global rest
 rest=xr if src else w[0]
 g=J[f,19:22] if side=='L'else J[f,10:13]
 v=(p-g[1])@fold(g)
 tt=xref if src else knees
 return {str(x):[pts(v,tt,x,h)for h in (50,55,60,65,70)]for x in [-10,0,10]}
def ht(p,tt):
 global rest
 rest=w[0]
 pp=p-J[160,19]*np.array([0,1,1]);out={}
 for x in [-76,-60,-45,-30,30,45,60,76]:
  q=[]
  for y in [-105,-85,-74,-65,-54,-44,-34,-24,-10,0,15]:
   g,z=qhit(pp,tt,x,y);g=g[(g<0)&(g>-145)]
   q.append(round(float(g.min()),3)if len(g)else None)
  out[str(x)]={'heights':q,'drop_mm':round(float(q[2]-q[6]),3)}
 return out
sf=np.load('V53.5/Temp/shorts.npz')['f']
body=np.array([candidate['b'+str(f)]for f in range(172)])
shorts=np.array([candidate['s'+str(f)]for f in range(172)])
def elastic(ctrl,trial,faces,lo,hi):
 edges=k.edges(faces)
 edges=edges[(ctrl[0,edges,2].min(1)>lo)&(ctrl[0,edges,2].max(1)<hi)]
 def l(p):return np.linalg.norm(p[:,edges[:,0]]-p[:,edges[:,1]],axis=2)
 a,b=l(ctrl),l(trial)
 reports={}
 mask=(a[0]>.5)
 for label,arr in [('Y0',a),('Y1',b)]:
  r=arr[:,mask]/a[0,mask]
  reports[label]=dict(edges=int(mask.sum()),min=float(r.min()),peak=float(r.max()),fmax=int(np.argmax(r.max(1))),F150_peak=float(r[150].max()),F160_peak=float(r[160].max()),F160_q01_50_99=np.percentile(r[160],[1,50,99]).tolist())
 return reports
K={}
for f in range(149,167):
 K[str(f)]={'X':{'L':shaft(ref[f],f,'L',True)}}
 for n,p in [('Y0',w),('Y1',body)]:
  K[str(f)][n]={s:shaft(p[f],f,s) for s in ['L','R']}
 print(f,*[round(K[str(f)][v]['L']['0'][2],2)for v in ['X','Y0','Y1']],K[str(f)]['Y1']['R']['0'][2])
hdata={'Y0':ht(w[160],t),'Y1':ht(body[160],t),'Y0short':ht(u[160],sf),'Y1short':ht(shorts[160],sf)}
for i,o in hdata.items():print(i,o['45']['drop_mm'],o['30']['drop_mm'])
print([x for x in checks['frames'].items() if x[1]],[x for x in checks['extra'].items() if x[1]])
out=dict(files={str(x.name):sha256(x.read_bytes()).hexdigest()for x in [P/'Tools/body5311.py',P/'Tools/body5311.npz']},test='Isolated Y1 modifiers on X1; same motion as parent master, before skirt changes.',units='mm',knee_info='At the reference knee center, along hip-knee-ankle bisector [50,55,60,65,70] mm. Signed separation perpendicular to bisector, larger than zero is open; transverse offset -10, 0, +10 mm. Reference exposed left knee only.',knee=K,hip_info='F160. Height along Z relative to hip center. Columns = Y offsets [-105,-85,-74,-65,-54,-44,-34,-24,-10,0,15]; drop = height(-74)-height(-34). Keys = X cuts in mm.',hip=hdata,seat_min_Z=dict(Y0=float(u[160,:,2].min()),Y1=float(shorts[160,:,2].min())),skin_static_peak=float(np.linalg.norm(body[0]-w[0],axis=1).max()),strain=dict(knee=elastic(w,body,t,420,710),root=elastic(w,body,t,800,975),short=elastic(u,shorts,sf,0,2000)),checks_info="Count of intersecting triangle pairs when nonzero. leg skin self, safety shorts self, leg skin vs shorts/stockings/white skirt/blue coat, shorts vs white skirt or blue coat. Extra steps are individual additional knee rotations at F160 in degrees, including zero.",checks=checks)
print(out['strain'])
(A/'body5311.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
