from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *

import cloth538 as cl
def setfield(o,d,inner,weight):
 group=B.node_groups.new('V53.9 · '+('内搭随形' if inner else '外衣贴里'),'GeometryNodeTree')
 mod=o.modifiers.new(group.name,'NODES')
 for i in ['INPUT','OUTPUT']:group.interface.new_socket(name='Geometry',in_out=i,socket_type='NodeSocketGeometry')
 L=group.links.new
 def node(n,x,y):
  a=group.nodes.new(n);a.location=(x*210,y*190);return a
 if False:
  mod2=o.modifiers.new('V53.9 · 裁面采样','SUBSURF');mod2.subdivision_type='SIMPLE';mod2.levels=1;mod2.render_levels=1
  o.modifiers.move(len(o.modifiers)-1,len(o.modifiers)-2)
 cl.attr(o,'V539_d',d*.001,'FLOAT_VECTOR')
 cl.attr(o,'V539_w',weight)
 def attr(n,dt,x,y):
  r=node('GeometryNodeInputNamedAttribute',x,y);r.data_type=dt;r.inputs['Name'].default_value=n;return r.outputs[0]
 def math(op,a,b,x,y):
  i=node('ShaderNodeMath',x,y);i.operation=op;L(a,i.inputs[0])
  if type(b)in [float,int]:i.inputs[1].default_value=b
  else:L(b,i.inputs[1])
  return i.outputs[0]
 def vec(op,a,b,x,y):
  i=node('ShaderNodeVectorMath',x,y);i.operation=op;L(a,i.inputs[0])
  if b:L(b,i.inputs[3 if op=='SCALE'else 1])
  return i.outputs[0]
 u=node('GeometryNodeSetPosition',1,2);L(node('NodeGroupInput',0,2).outputs[0],u.inputs[0]);disp=attr('V539_d','FLOAT_VECTOR',0,1)
 if not inner:
  ref=node('GeometryNodeObjectInfo',-5,-1);ref.inputs[0].default_value=B.objects[o['v539ref']];ref.transform_space='RELATIVE'
  near=node('GeometryNodeProximity',-4,-1);L(ref.outputs['Geometry'],near.inputs['Geometry'])
  ll=vec('LENGTH',disp,None,-4,-3).node.outputs[1]
  value=math('DIVIDE',math('MAXIMUM',math('SUBTRACT',near.outputs['Distance'],.004,-3,-1),0,-2,-1),math('MAXIMUM',ll,.000001,-2,-2),-1,-1)
  disp=vec('SCALE',disp,math('MINIMUM',value,1,-1,0),0,0)
 L(disp,u.inputs['Offset'])
 oinfo=node('GeometryNodeObjectInfo',1,0);oinfo.inputs[0].default_value=inner if inner else B.objects[o['v539ref']];oinfo.transform_space='RELATIVE'
 t=node('GeometryNodeProximity',2,0);L(oinfo.outputs['Geometry'],t.inputs['Geometry'])
 pos=node('GeometryNodeInputPosition',2,1).outputs[0]
 direction=vec('NORMALIZE',vec('SUBTRACT',t.outputs['Position'],pos,3,1),None,4,1)
 val=math('SUBTRACT',t.outputs['Distance'],.00133 if inner else .00235,3,0)
 val=math('MAXIMUM',val,0,4,0);val=math('MINIMUM',val,.023 if inner else .021,5,0)
 amt=math('MULTIPLY',val,attr('V539_w','FLOAT',4,-1),6,0)
 v=node('GeometryNodeSetPosition',8,2);L(u.outputs[0],v.inputs[0]);L(vec('SCALE',direction,amt,7,1),v.inputs['Offset'])
 L(v.outputs[0],node('NodeGroupOutput',9,2).inputs[0]);mod.node_group=group
def field(o,t,inner,seam):
 p,faces,m=indexed(o,C.evaluated_depsgraph_get())
 x,y,z=p.T;ax=abs(x)
 if inner:
  mask=sm(z,1057,1150)*sm(z,1420,1375)
  mask*=1.-.64*sm(z,1364,1401)*sm(75.,1.,75.)
  amount=1.68;span=8.3
  ctrl=mask*.985*(1-.31*sm(ax,31,0)*sm(-y,90,128))
 else:
  sg=tree(*seam)
  dist=np.array([sg.find_nearest(r)[3]for r in p])
  mask=sm(z,1112,1195)*sm(z,1340,1295)*sm(dist,6.,61.)*sm(ax,159.,116.)
  mask*=1-.55*sm(-y,102,126)*sm(z,1258,1304)*sm(ax,56,15)
  ctrl=mask*.84
  amount=3.9;span=15.8
  ctrl*=.48+.52*sm(ax,10,44)
 i=np.flatnonzero(mask>0);v=p[i];a=np.array([t.find_nearest(q)[0][:]for q in v])-v
 length=np.maximum(.01,k.lens(a))
 a*=((length-amount).clip(0,23 if inner else 34)/length)[:,None]
 if inner:
  a[:,0]*=sm(ax[i],4,25)
  a*=1-.39*(sm(ax[i],28,0)*sm(-y[i],108,132))[:,None]
 else:
  a[:,0]*=sm(ax[i],5,38)
 d=p*0
 for j in range(0,len(i),250):
  b=v[j:j+250]
  dd=np.sum(((b[:,None]-v[None,:])/span)**2,axis=2)
  w=np.exp(-.5*dd)*(length[None,:]**(-1.8 if not inner else -.64))
  d[i[j:j+250]]=w@a/w.sum(1,keepdims=True)
 d*=mask[:,None]*(.0 if inner else .53)
 return p,d,ctrl
def apply(sc,oo,src):
 activate(sc,0)
 for inner,n,r in [(True,'Dress','0972'),(False,'0940','Dress')]:
  dg=C.evaluated_depsgraph_get();o=oo[n]
  p,d,c=field(o,tree(*geom(oo[r],dg)),inner,geom(oo['0943'],dg))
  o['v539ref']=oo[r].name
  if (R9/'Tools'/('pad'+n+'.npy')).exists():
   s=np.load(R9/'Tools'/('pad'+n+'.npy'));d*=s[:,None];c*=s
  setfield(o,d,oo[r]if inner else None,c);o.update_tag();C.view_layer.update()
  print('fit',n,np.max(k.lens(d)),flush=True)
if __name__=='__main__':
 sc,oo,src=get();apply(sc,oo,src)
 for f in [0,171,37,130,160,75,25,140]:
  e,t,l=chk(sc,oo,f)
  print(f,l,flush=True)
  if f in [171]:
   obj=parts(oo,C.evaluated_depsgraph_get(),['0972','Dress','0940'])
   print(calc(obj),metrics(t)[:7],flush=True)
 if 'view' in sys.argv:
  import render538 as rr
  rr.dst=U9;rr.engine();rr.render(sc,'fit',[12,0,21,1,18])
