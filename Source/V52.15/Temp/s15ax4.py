"""V52.15. Alternate cut of the front underarm fold for the existing coat.
The free return rides ahead of the inside sleeve. The original rig releases it
when the arm rises. No extra faces, seams, UV islands or skin constraints.
Values are target coordinates in the F171 neck-normalised garment, millimetres.
"""
import numpy as np
from core15 import activate,rigof
from sleeve12 import spin,mesh,points
from sleeve13 import coords
def apply(sc,ob,k):
 activate(sc,171)
 o=ob['0940'];m=o.data;v=points(mesh(o));r=spin(rigof(sc),o)
 dst=v.copy();sk=m.shape_keys
 # Front tuck from armscye to waist, easing into the original lower side seam.
 for sg,ids in [(-1,[142,137,143,138,160,475,476,477,479]),(1,[354,2497,352,355,347,356,350,358,357])]:
  for i,(x,y,z) in zip(ids,[
   (131.,-59.,1253.8),(141.,-43.5,1249.5),
   (143.5,-45.5,1235.),(137.,-32.,1231.),
   (115.,-75.,1232.),(139.,-35.,1204.),
   (109.,-64.,1203.),(124.,-32.,1178.),
   (108.,-59.,1177.)]):
   assert not m.attributes['pin50_2'].data[i].value
   if i==347:x,y,z=112.,-77.,1231.
   if i==352:z=1232.6
   if i==356:x,z=136.5,1205.
   if i==358:x,z=119.,1181.
   dst[i]=[sg*x,y,z]
 d=dst-v;sel=np.linalg.norm(d,axis=1)>.001
 inv=np.linalg.inv(r[sel])
 delta=np.einsum('ijk,ik->ij',inv,d[sel])
 for name in ['V523_RelaxFit','529 · 左臂保留垂放']:
  a=sk.key_blocks[name].data;s=coords(a)
  mask=(v[sel,0]>0) if name.startswith('529') else np.ones(len(delta),bool)
  s[sel]+=delta*mask[:,None]
  a.foreach_set('co',np.ascontiguousarray(s*.001,'f').ravel())
 sk.update_tag();m.update();o.update_tag()
 activate(sc,0)
 return dict(panel='0940',mode='V523_RelaxFit + 529 · 左臂保留垂放',changed=int(sel.sum()),peak_mm=float(np.linalg.norm(delta,axis=1).max()))

