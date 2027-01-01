import bpy,numpy as np,runpy,math
from mathutils import Matrix
from pathlib import Path
def apply(s,theta=1.68):
 old=s.frame_current;s.frame_set(1)
 B=runpy.run_path(str(Path(__file__).resolve().parent/'apply.py'))
 arm=s.objects[B['N'][5]];world=B['world'];pts=B['pts'];L=bpy.context.view_layer
 orig=world(arm);pivot=np.array([orig[:,0].max()+.2,-16.,1292.])
 R=np.array(Matrix.Rotation(math.radians(theta),3,'Z'))
 target=(orig-pivot)@R.T+pivot
 for it in range(6):
  arm.data.update();L.update()
  ds=target-world(arm);err=float(np.linalg.norm(ds,axis=1).max())
  if err<.0005:break
  pos=pts(arm);pos+=ds@np.linalg.inv(np.array(arm.matrix_world)[:3,:3]).T*.001
  arm.data.vertices.foreach_set('co',np.ascontiguousarray(pos,'f').ravel())
 assert err<.01
 s.frame_set(old);L.update()
 return dict(angle_deg=theta,pivot=pivot.tolist(),moved_mm=np.percentile(np.linalg.norm(orig-target,axis=1),[0,50,100]).tolist(),error_mm=err)
