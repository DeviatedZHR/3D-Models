"""Conservative, temporally invariant footprint on the two wrist-to-elbow transitions."""
from pathlib import Path
import numpy as np
T=Path(__file__).parent
def bake():
 root=T.parent/'Temp';d=np.load(root/'warpTest/motion.npz')
 for k in ('0938','0939'):
  li=np.load(root/f'clothFormal_{k}.npz')['li'];a=np.load(T/f'static{k}.npz')['attribute'];c=np.load(root/f'clothUV_{k}.npz')
  f=d[k+'f'];s=a[f,:2].astype('d')*float(c['res'])/float(c['ppm'])
  p=d[k+'p'][np.arange(172)[:,None,None],f].astype('d')
  r=np.linalg.norm(s-np.roll(s,1,2),axis=-1)/np.linalg.norm(p-np.roll(p,1,2),axis=-1)
  q=np.ones(int(li.max())+1)
  np.maximum.at(q,li[f].ravel(),np.broadcast_to(r.max(2)[...,None],f.shape).ravel())
  # Minimise loss of detail when projected yarn width is already adequate.
  w=np.minimum(1.,1.65/q[li]).astype('f')
  print(k,len(w),w.min(),np.mean(w<1),np.mean(w<.55))
  np.save(T/f'foot{k}.npy',w)
def apply(s,o):
 import bpy
 for k in ('0938','0939'):
  obj=o[k];m=obj.data;tree=m.materials[0].node_tree
  w=np.load(T/f'foot{k}.npy')
  assert len(w)==len(m.loops)
  name='KS541_Footprint';a=m.attributes.new(name,'FLOAT','CORNER')
  a.data.foreach_set('value',w)
  N=tree.nodes;fade=N['亚像素抑制'];f=fade.inputs[0];src=f.links[0].from_socket
  q=N.new('ShaderNodeAttribute');q.name=q.attribute_name=name;q.label='运动区投影纱宽';q.parent=fade.parent;q.location=(1080,1370)
  b=N.new('ShaderNodeMath');b.operation='MULTIPLY';b.label='局部最小采样宽度';b.parent=fade.parent;b.location=(1320,1350)
  tree.links.new(src,b.inputs[0]);tree.links.new(q.outputs['Fac'],b.inputs[1]);tree.links.new(b.outputs[0],f)
  m.update();obj.update_tag()
 bpy.context.view_layer.update()
if __name__=='__main__':bake()
