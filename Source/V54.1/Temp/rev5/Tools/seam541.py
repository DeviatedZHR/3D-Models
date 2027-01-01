"""Local easing of sleeve seam flow. No change to rest position, UV, topology or rig."""
from pathlib import Path
import numpy as np
def apply(scene,ob,strength=.58,radius=25):
 obj=ob['0940']
 if obj.data.users>1:obj.data=obj.data.copy()
 arr=np.load(Path(__file__).with_name('flow541.npz'))
 attr=obj.data.attributes['KS16s_flow']
 p=np.array([v.co[:]for v in obj.data.vertices])*1000
 d=np.linalg.norm(p-(p[126]+p[127])/2,axis=1)
 q=np.clip((radius-d)/(radius-5),0,1)
 w=strength*q*q*(3-2*q)
 new=arr['flow']+.43*arr['change']*(1-w[:,None])*arr['rise'][:,None]
 attr.data.foreach_set('vector',(new*.001).astype('f').ravel())
 obj.data.update();obj.update_tag()
