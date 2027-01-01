"""Orthographic registration fixed by blue lapel ends at 5.48 s, never by the brooch."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
from validate import meshdata
stamp=args[0]if args else 'final'
load(dst if stamp=='final' else D/'Temp'/(stamp+'.blend'))
data={};summary={}
for sc in B.scenes:
 k=sc['trial']
 if k[0]!='R':continue
 C.window.scene=sc;camera(sc,'match')
 C.view_layer.update()
 cam=sc.camera;dg=C.evaluated_depsgraph_get()
 mat=np.array(cam.calc_matrix_camera(dg,x=1440,y=1140)@cam.matrix_world.inverted())
 m=meshdata(sc)
 def project(p):
  q=p@mat[:3,:3].T+mat[:3,3];q[:,0]=(q[:,0]+1)*720;q[:,1]=(1-q[:,1])*570
  return q
 for n in ['Metal','Seat','Pin','0957','0969','0970','0948','0949','0950','0937','0940','Dress','0972']:
  if n not in m:continue
  p,f=m[n];q=project(p);tr=q[f]
  data[k+'_'+n]=tr[(tr[:,:,0].max(1)>=0)&(tr[:,:,1].max(1)>=0)&(tr[:,:,0].min(1)<=1440)&(tr[:,:,1].min(1)<=1140)]
 lap=project(m['0937'][0])
 metal=m['Metal'if 'Metal'in m else '0957'][0]
 p=metal[metal[:,2]>1.312]
 right=p[p[:,0].argmax()];left=p[p[:,0].argmin()]
 l,r=project(np.array([left,right]))
 if '0969'in m:metal=np.vstack([metal,m['0969'][0]])
 proj=project(metal)
 tip=proj[proj[:,1].argmin()]
 # Marked centre tip of the white scallop in the full registration render and in the original.
 summary[k]=dict(lapel_px=float(np.ptp(lap[:,0])/1.5),span_px=float(np.linalg.norm(l[:2]-r[:2])/1.5),wings=np.array([l[:2],r[:2]]).tolist(),peak=tip[:2].tolist(),white_field_px=float((tip[1]-270)/1.5),width=float((right[0]-left[0])*1000))
np.savez_compressed(D/'Temp/project.npz',**data)
dump(D/'Temp/geom.json',summary)
print({k:(v['width'],v['white_field_px'])for k,v in summary.items()})

