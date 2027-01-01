"""T1-to-U1: six force proxies on each mesh, tiny fixed pattern revisions and UV split welding."""
import bpy,numpy as np
from pathlib import Path
def weld(o):
 mod=o.modifiers.new('V53.6 · 接缝焊合','WELD');mod.merge_threshold=5.e-7;mod.mode='ALL';return mod
def sm(v,a,b):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def key(o,d):
 m=o.shape_key_add(name='V53.6 · 局部裁片余量',from_mix=False)
 dst=np.empty_like(d,'f');m.data.foreach_get('co',dst.ravel())
 dd=d@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T
 m.data.foreach_set('co',np.ascontiguousarray(dst+dd/1000.,'f').ravel())
 m.value=1;m.slider_max=3.;return m

def configure(n,o):
 import kit535 as k
 p=k.v[k.lab==n];x,y,z=p.T;X=np.abs(x);sg=np.sign(x)
 mods=[m for m in o.modifiers if m.name.startswith('V53.5')]
 for m in mods[1:]:m.show_viewport=False;m.show_render=False
 mod=mods[0]
 g=mod.node_group=mod.node_group.copy();nodes=g.nodes;link=g.links.new
 out=next(b for b in nodes if b.type=='SET_POSITION')
 off=out.inputs['Offset'].links[0].from_socket
 margin=next(b for b in nodes if b.type=='MATH'and b.operation=='SUBTRACT').inputs[0]
 def add(t,X,Y):
  node=nodes.new(t);node.location=(X,Y);return node
 def vm(op,a,b,X,Y):
  node=add('ShaderNodeVectorMath',X,Y);node.operation=op
  link(a,node.inputs[0]);link(b,node.inputs['Scale' if op=='SCALE' else 1]);return node.outputs[0]
 if n=='0937':
  ctr=np.array([[j*a,b,c]for j in [-1,1]for a,b,c in [(113,30,1385),(116,16,1386),(104,47,1380)]])
  r=sm(X,38,95)*sm(y,-47,0)*sm(z,1307,1353)
 else:
  ctr=np.array([(142,24,1254),(141,6,1250),(150,33,1258),(142,46,1288),(138,57,1296),(142,-11,1247)],float);ctr[:,0]*=np.sign(x.mean())
  r=sm(106-abs(z-1257),0,59)*sm(X,217,160)*sm(y,-61,-13)
 idx=k.lens(p[None]-ctr[:,None]).argmin(1)
 w=np.exp(-.5*(k.lens(p[:,None]-p[idx][None])/26.)**2);w*=r[:,None]/np.maximum(w.sum(1,keepdims=True),1.e-9)
 val=None
 for j,i in enumerate(idx):
  name='U1_contour'+str(j)
  a=o.data.attributes.new(name,'FLOAT','POINT');a.data.foreach_set('value',np.ascontiguousarray(w[:,j],'f'))
  h=120-425*j
  at=add('GeometryNodeInputNamedAttribute',860,h-210);at.data_type='FLOAT';at.inputs['Name'].default_value=name
  q=add('GeometryNodeFieldAtIndex',860,h);q.data_type='FLOAT_VECTOR';link(off,q.inputs['Value']);q.inputs['Index'].default_value=int(i)
  v=vm('SCALE',q.outputs['Value'],at.outputs['Attribute'],1070,h)
  val=v if val is None else vm('ADD',val,v,1280,h)
 scale=add('ShaderNodeVectorMath',1510,0);scale.operation='SCALE';link(val,scale.inputs[0]);val=scale.outputs[0]
 mix=add('ShaderNodeMix',1710,0);mix.data_type='VECTOR';link(off,mix.inputs[4]);link(val,mix.inputs[5]);link(mix.outputs[1],out.inputs['Offset'])
 out.location=(1950,320);next(b for b in nodes if b.type=='GROUP_OUTPUT').location=(2170,320)
 return margin,scale.inputs['Scale'],mix.inputs[0]
D={'0937':{626:(0,.53,0),631:(0,.53,0),636:(0,.53,0),608:(0,.76,0),189:(.29,0,0),621:(0,0,1.7),465:(0,0,-.53),496:(0,.83,0),618:(0,0,1.)},'0938':{139:(.95,0,-.73),138:(-1.,0,0)},'0939':{847:(-.53,0,0),815:(.21,0,0),816:(.21,0,0),798:(-.67,0,0),830:(1.,0,0),808:(0,0,.21),923:(0,0,.21)}}
def shape(n,o):
 d=np.zeros((len(o.data.vertices),3),'d')
 for i,v in D[n].items():d[i]=v
 return key(o,d)
def adjust_seam(obs):
 import kit535 as k
 a=k.v[k.lab=='0943'];d=a*0.
 for n,i,v in [('0937',495,(0,-1.15,0)),('0939',808,(0,0,.34))]:
  u=k.v[k.lab==n][i]
  d[k.lens(a-u)<.02]=v
 return key(obs['0943'],d)
def apply(obs):
 adjust_seam(obs)
 for n in ['0937','0938','0939']:
  o=obs[n];shape(n,o);a,b,c=configure(n,o);a.default_value=.006 if n=='0937' else .0088;b.default_value=1.15;c.default_value=1.;weld(o)