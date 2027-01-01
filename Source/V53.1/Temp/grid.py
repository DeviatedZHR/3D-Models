import numpy as np, sys
sys.path.insert(0,'../V53/Tools')
from stretch53 import groups, length
d=np.load('../V53/Temp/P3.npz');v=np.load('../V53/Temp/filmP3.npy',mmap_mode='r');s,lab,i=groups(d,True)
I=i['0940'];a=lab=='0940';p=v[1,a];q=v[37,a];e=d['edge'][a[d['edge'][:,0]]]-I;t=d['f'][a[d['f'][:,0]]]-I
pins=np.load('Temp/easePins.npy')

import area53 as am
f,film,fs,cloth,coat,src=am.load_source('P3')
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
lengths=length
from pathlib import Path
code=Path("Tools/ease531.py").read_text("utf8").split("def apply")[0].split("def fit")[1]
exec("def fit"+code.replace("1.256-.083*weight","r1-r2*weight").replace('1.46-w/l)/.22','(r3+.05)-w/l)/.18').replace("1.48-base/l)/.22","r3-base/l)/.16").replace('reach*24','reach*r4').replace('range(400)','range(245)').replace('range(100)','range(64)').replace("spring=.009","spring=r5").replace("(-13-y)/26","(r6-y)/26"))
sm=smooth
exec('def panel'+Path("Tools/contour531.py").read_text('utf8').split('def panel')[1].split('def skirt')[0].replace('g*=.91','g*=r7').replace('dy=.48','dy=r8'))
def solve(j):
 t=fs[j][coat]-I
 pair=np.vstack([e,t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
 return fit(p.astype('d'),film[j,a].astype('d'),pair,pins,e)
def res(delta,j):
 vs=film[j].copy();vs[a]+=delta
 x=am.sample(vs,rest,fs[j],cloth,coat)
 b=s['upper'];lt=length(vs[b[:,0]]-vs[b[:,1]])/length(rest[b[:,0]]-rest[b[:,1]])
 return [x['boxPct'],x['coatPct'],x['largest'],np.round(np.percentile(lt,95),4)]
rr=np.random.default_rng(531)
scores=[]

for j in range(123):
 r1,r2,r3,r4,r5,r6,r7,r8=rr.uniform([1.19,.042,1.28,15,.008,-22,.76,-.77],[1.306,.13,1.575,30,.028,-3,1,.16])
 p=v[1,a].astype('d');p+=panel(p);rest=v[1].copy();rest[a]=p
 a37=solve(37);x=res(a37,37)
 if x[0]<20.8 and x[3]<1.54:
  a13=solve(13);z=res(a13,13);u=res(.5*a37+.5*a13,25)
  score=x[0]+.3*z[0]+.5*u[0]+50*(x[3]-1.50)+.00016*x[2]+.34*x[1]+.24*u[1]-.7*r7
  scores.append([score,j,r1,r2,r3,r4,r5,r6,r7,r8,*x,*z,*u])
  if score<=min(t[0]for t in scores):print(np.round(scores[-1],4),flush=True)
np.save("Temp/fitGrid.npy",np.array(sorted(scores)))
