"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
p=next((root.parents[1]/'基石少女-V54.1-定档').glob('*.blend'))
sha=hashlib.sha256(p.read_bytes()).hexdigest()
assert sha=='a49042451d397c69163b17d47b7404322108ee8a2443cafb876eb9e635326fb1'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]
import sys
sys.path.insert(0,str(root))
from pose import maps,displace
o=objects['out']
d=dict(np.load(dest/'fit.npz')); fields=d['features']
name='实验 · 叠裙净空'
# An indexed helper after the final weld. Contains only vectors, no garment faces.
q=bpy.data.meshes.new(name+' · 四组向量')
q.from_pydata([(0.,0.,0.)]*fields.shape[1],[],[]);q.update()
for j in range(4):
 attr=q.attributes.new('push'+str(j),'FLOAT_VECTOR','POINT')
 attr.data.foreach_set('vector',fields[j].astype('f').ravel())
helper=bpy.data.objects.new(name+' · 采样表',q);s.collection.objects.link(helper)
helper.hide_render=True;helper.hide_set(True);helper.hide_select=True
g=bpy.data.node_groups.new(name,'GeometryNodeTree')
for t in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=t,socket_type='NodeSocketGeometry')
def node(t,x,y,label=''):
 a=g.nodes.new(t);a.location=(x,y);a.label=label;return a
def link(a,b):g.links.new(a,b)
def fill(dst,value):
 if isinstance(value,(float,int)):dst.default_value=value
 else:link(value,dst)
inp=node('NodeGroupInput',-1730,450);out=node('NodeGroupOutput',1490,420)
mesh=inp.outputs[0];pos=node('GeometryNodeInputPosition',-1700,190)
def sample(geo,val,index,px,py,label):
 a=node('GeometryNodeSampleIndex',px,py,label);a.data_type='FLOAT_VECTOR';a.domain='POINT'
 link(geo,a.inputs['Geometry']);link(val,a.inputs['Value']);fill(a.inputs['Index'],index)
 return a.outputs['Value']
def height(index,y):
 p=sample(mesh,pos.outputs[0],index,-1450,y,'衣片取样 '+str(index));a=node('ShaderNodeSeparateXYZ',-1240,y);link(p,a.inputs[0]);return a.outputs['Z']
def op(op,x,y,c,d,label=''):
 a=node('ShaderNodeMath',x,y,label);a.operation=op;fill(a.inputs[0],c);fill(a.inputs[1],d);return a.outputs[0]
h=op('SUBTRACT',-1020,120,height(1476,250),height(2048,-60),'前后相对高度（米）')
ref=node('GeometryNodeObjectInfo',-1040,-320,'衣片局部变形向量');ref.inputs['Object'].default_value=helper
idx=node('GeometryNodeInputIndex',-1040,-720)
def ramp(a,b,lo,hi,x,y):
 r=node('ShaderNodeMapRange',x,y);r.interpolation_type='SMOOTHSTEP'
 link(h,r.inputs[0])
 for j,v in enumerate([a/1000,b/1000,lo,hi]):r.inputs[j+1].default_value=v
 return r.outputs[0]
total=None
for j,(a,b,c,fade) in enumerate(maps):
 y=190-j*410
 fac=ramp(a,b,0.,c*.001,-760,y)
 if fade:fac=op('MULTIPLY',-320,y,fac,ramp(*fade,1.,0.,-540,y))
 field=node('GeometryNodeInputNamedAttribute',-240,y-120);field.data_type='FLOAT_VECTOR';field.inputs['Name'].default_value='push'+str(j)
 v=sample(ref.outputs['Geometry'],field.outputs['Attribute'],idx.outputs[0],-20,y,['侧叠裙','后衣摆 A','后衣摆 B','侧衣摆'][j])
 product=node('ShaderNodeVectorMath',210,y);product.operation='SCALE';link(v,product.inputs[0]);link(fac,product.inputs['Scale'])
 if total is None:total=product.outputs[0]
 else:
  plus=node('ShaderNodeVectorMath',340+j*195,240-j*165);plus.operation='ADD';link(total,plus.inputs[0]);link(product.outputs[0],plus.inputs[1]);total=plus.outputs[0]
patch=node('GeometryNodeSetPosition',1200,430,'仅调整外衣下摆')
link(mesh,patch.inputs['Geometry']);link(total,patch.inputs['Offset']);link(patch.outputs[0],out.inputs[0])
mod=o.modifiers.new(name,'NODES');mod.node_group=g
o['OpenCloth541']='B1 试验副本。末尾修改器开关用于 A/B 对比。只适用现有焊接后顶点顺序。'
v0=np.load(dest/'out.npz')['p']
for fr in [0,37,144,155,158,160,161,163,171]:
 s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get();v=read(o,dg)[0];target=v0[fr]+displace(v0[fr],fields)
 err=np.linalg.norm(v-target,axis=1).max()
 print('test',fr,len(v),err,np.max(np.linalg.norm(v-v0[fr],axis=1)),flush=True)
 assert err<.001
s.frame_set(161)
new=root/'基石少女-V54.1-叠裙修正试验.blend'
assert not new.exists(), 'Refuse to overwrite an existing experiment'
bpy.ops.wm.save_as_mainfile(filepath=str(new),compress=True,relative_remap=True,copy=True)
print('saved experimental copy',new,new.stat().st_size)