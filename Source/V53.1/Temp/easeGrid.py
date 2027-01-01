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
exec("def fit"+code.replace("1.26-.068*weight","1.26-r1*weight").replace('1.46-w/l)/.22','(r2+.05)-w/l)/.18').replace("1.48-base/l)/.22","r2-base/l)/.16").replace('1.475,w-.033*l','r3,w-.025*l').replace('.38*smooth','r4*smooth').replace('1.80*l','1.77*l').replace('reach*24','reach*r5').replace('range(300)','range(155)').replace('range(100)','range(45)'))
def solve(j):
 t=fs[j][coat]-I
 pair=np.vstack([e,t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
 return fit(p.astype('d'),film[j,a].astype('d'),pair,pins,e)
def res(delta,j):
 vs=film[j].copy();vs[a]+=delta
 x=am.sample(vs,film[1],fs[j],cloth,coat)
 b=s['upper'];lt=length(vs[b[:,0]]-vs[b[:,1]])/length(v[1,b[:,0]]-v[1,b[:,1]])
 return [x['boxPct'],x['coatPct'],x['largest'],np.round(np.percentile(lt,95),4)]
rr=np.random.default_rng(531)
scores=[]
for j in range(140):
 r1,r2,r3,r4,r5=rr.uniform([.03,1.35,1.43,.09,12],[.12,1.58,1.61,.6,26]);a37=solve(37);x=res(a37,37)
 if x[0]<19 and x[3]<1.525:
  a13=solve(13);z=res(a13,13);u=res(.72*a37+.28*a13,25)
  score=x[0]+1.0*z[0]+.65*u[0]+100*(x[3]-1.50)+.00025*x[2]+.3*x[1]
  scores.append([score,j,r1,r2,r3,r4,r5,*x,*z,*u])
  if score<=min(t[0]for t in scores):print(np.round(scores[-1],4),flush=True)
np.save("Temp/easeGrid.npy",np.array(sorted(scores)))