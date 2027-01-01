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

import json
R=Path('V53.11');A=R/'Audit';U=R/'Temp'
y1=np.load(U/'bodyTestf.npz')
sf=np.load('V53.5/Temp/shorts.npz')['f']
out=dict(info='F160 mm. X from midline, Y and Z relative to left hip of each rig. In the lower YZ section, all negative Z intersections of rays parallel to Z in [-160,0]. In rear YZ section all positive Y intersections up to 260, measured on rays parallel to Y. PMX D and X use part 10 apparel only, not bare skin. Multiple crossings are expected on layered clothing. Do not compare the D coat outer envelope directly to X shorts or Y-series skin.',x=[-76,-60,-45,-30,30,45,60,76],y=[-74,-54,-34,-14,0],z=[-85,-55,-25,0],sections={})
for label in ['D','X','Y0','Y1','Y0short','Y1short']:
 if label in ['D','X']:
  q=np.load(f'V53.10/Temp/pose{label}.npz');p=q['v'][160];tt=q['f'];tt=tt[(q['part'][tt]==10).all(1)];center=q['joints'][160,19]
 else:
  p={'Y0':w[160],'Y1':y1['b160'],'Y0short':u[160],'Y1short':y1['s160']}[label]
  tt=sf if 'short' in label else t
  center=a
 p=p-center*np.array([0,1,1]);rest=p
 row={}
 for x in out['x']:
  row[str(x)]={'lowerZ':[[round(float(v),3) for v in np.sort(qhit(p,tt,x,yy)[0]) if v<0 and v>-160]for yy in out['y']],'rearY':[[round(float(v),3) for v in np.sort(qhit(p[:,[0,2,1]],tt,x,zz)[0])if v>0 and v<260]for zz in out['z']]}
 out['sections'][label]=row
 print(label,row['60'])
(A/'bodyPosterior.json').write_text(json.dumps(out,indent=1,allow_nan=False),'utf8')
