"""V38 local tailoring over preserved PMX bindings, in the frame-1 A-pose."""
import numpy as np, bpy
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3.-2.*x)
def apply(s):
 assert s.frame_current==1
 report={}
 for n in ['31 · 右叶 · 双折领巾','31 · 左叶 · 双折领巾','31 · 立领与挂颈胸片','31 · 银星胸针与穿环','33 · 银星冠片','33 · 胸针榫座']:
  o=s.objects[n];d=o.data
  assert d.users==1 and d.shape_keys is None
  W=np.array(o.matrix_world)
  v=np.empty((len(d.vertices),3),'f');d.vertices.foreach_get('co',v.ravel())
  A=(v@W[:3,:3].T+W[:3,3])*1000;D=np.zeros_like(A);x,y,z=A.T
  if '右叶' in n:
   # Widen & swing out the lower lobe, preserving the knot and folded depth.
   wave=smooth((1284.-z)/95.);drop=smooth((1258.-z)/119.)
   D[:,0]=wave*(26.+.22*(x-6.))+drop*10.
   D[:,1]=-wave*(1.15-.078*(x-6.))
   D[:,2]=wave*(.9-.07*(x-6.))+drop*2.
  elif '左叶' in n:
   wave=smooth((1282.-z)/99.)
   D[:,0]=wave*(6.0+.046*(x+50))
   D[:,1]=-wave*.7
   D[:,2]=smooth((1275.-z)/162.)*6.
  elif '立领' in n:
   # Pull in only the collar wings, preserving the neck-contact zone.
   t=smooth((abs(x)-41.)/12.)*smooth((z-1350.)/24.)*smooth((1394.-z)/12.)*smooth((32.-y)/22.)
   D[:,0]=-np.sign(x)*t*3.3;D[:,2]=-2.1*t
  else:
   # Preserve lock, pin and crown; shorten only the lateral rigid extensions.
   t=smooth((np.abs(x)-29.)/36.)*smooth((z-1270.)/28.)
   D[:,0]=-np.sign(x)*4.37*t;D[:,1]=-1.65*t
   if n.startswith('33'):continue
  q=v+(D*.001)@np.linalg.inv(W[:3,:3]).T
  d.vertices.foreach_set('co',q.astype('f').ravel());d.update()
  report[n]=dict(width_mm=[float(np.ptp(x)),float(np.ptp(x+D[:,0]))],peak_mm=float(np.linalg.norm(D,axis=1).max()),changed=int(np.sum(np.linalg.norm(D,axis=1)>.01)))
 # Ink-selective tonal change on scarf only, with inherited 4096 texture and UV.
 mat=s.objects['31 · 左叶 · 双折领巾'].data.materials[0]
 assert mat==s.objects['31 · 右叶 · 双折领巾'].data.materials[0]
 tr=mat.node_tree;src=next(n for n in tr.nodes if n.type=='TEX_IMAGE')
 dst=[l.to_socket for l in src.outputs[0].links]
 def node(t,n,x,y):
  a=tr.nodes.new('ShaderNode'+t);a.label=n;a.location=(src.location.x+x,src.location.y+y);return a
 sat=node('HueSaturation','38 · 岩蓝纹饰',640,-256);sat.inputs['Saturation'].default_value=1.22;sat.inputs['Value'].default_value=.70
 split=node('SeparateColor','原图 · 饱和度',180,-485);split.mode='HSV'
 mask=node('MapRange','印花选择',417,-395);mask.interpolation_type='SMOOTHSTEP';mask.clamp=True
 mask.inputs[1].default_value=.132;mask.inputs[2].default_value=.430
 tr.links.new(src.outputs[0],split.inputs[0]);tr.links.new(split.outputs[1],mask.inputs[0]);tr.links.new(mask.outputs[0],sat.inputs['Fac'])
 tr.links.new(src.outputs[0],sat.inputs['Color'])
 for t in dst:tr.links.new(sat.outputs[0],t)
 report['silk']=dict(name=mat.name,image=src.image.name,dim=list(src.image.size),output_count=len(dst))
 bpy.context.view_layer.update()
 return report

