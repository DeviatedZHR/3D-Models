from pathlib import Path
import sys,bpy,numpy as np,json,time
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
from mathutils import Vector
D=np.load(T/'hoodGeo.npz');A=dict(np.load(T/'hoodAnim.npz'));B=dict(np.load(T/'hoodpbfew.npz'))
anchors={'0937':[559,447,441,437,450,578,575,576,579,580,582,583],'0940':[15,985]}
dest={}
for k,I in anchors.items():
 for t in ('before','after'):dest[t+k]=np.empty((172,len(I)))
for j in range(172):
 tr=b16.tree(A['Dress'][j],D['Dressf'])
 for tag,z in [('before',A),('after',B)]:
  for k,I in anchors.items():
   dest[tag+k][j]=[tr.find_nearest(Vector(p))[3] for p in z[k][j,I]]
print('anchors',anchors)
meas={}
for tag,z in dest.items():
 print(tag,'171',np.round(z[171],3),'median',np.median(z[171]))
 print(tag,'37',np.round(z[37],3),'median',np.median(z[37]))
 print(tag,'all',np.percentile(z,[0,50,100]))
 meas[tag]={'F171':z[171].tolist(),'F037':z[37].tolist(),'global_median':float(np.median(z)),'global_range':[float(z.min()),float(z.max())]}
(T/'hoodpbdistance.json').write_text(json.dumps({'anchors':anchors,'distance_mm':meas},indent=1),'utf8')

