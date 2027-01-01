from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base5310 import *
from cloth538 import attr

def attach(o,target,c,inner):
 name='V53.10 · '+('内搭净空' if inner else '衣片贴合')
 group=B.node_groups.new(name,'GeometryNodeTree')
 mod=o.modifiers.new(name,'NODES')
 for io in ('INPUT','OUTPUT'):group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=group.links.new
 def node(n,x,y):
  a=group.nodes.new(n);a.location=(x*200,y*200);return a
 def op(kind,a,b,x,y):
  i=node('ShaderNodeMath',x,y);i.operation=kind;link(a,i.inputs[0])
  if type(b) in (int,float):i.inputs[1].default_value=b
  else:link(b,i.inputs[1])
  return i.outputs[0]
 def vec(kind,a,b,x,y):
  i=node('ShaderNodeVectorMath',x,y);i.operation=kind;link(a,i.inputs[0])
  if b is not None:link(b,i.inputs['Scale']if kind=='SCALE'else i.inputs[1])
  return i.outputs[0]
 attr(o,'v5310_gain',c)
 ref=node('GeometryNodeObjectInfo',-5,0);ref.transform_space='RELATIVE';ref.inputs[0].default_value=target
 near=node('GeometryNodeProximity',-4,0);link(ref.outputs['Geometry'],near.inputs['Geometry'])
 pos=node('GeometryNodeInputPosition',-4,1)
 d=vec('SUBTRACT',near.outputs['Position'],pos.outputs[0],-3,1)
 amt=op('MAXIMUM',op('SUBTRACT',near.outputs['Distance'],.00127 if inner else .00218,-3,0),0,-2,0)
 limit=op('MINIMUM',amt,.0032 if inner else .015,-1,0)
 goal=vec('SCALE',vec('NORMALIZE',d,None,-2,1),limit,0,1)
 blur=node('GeometryNodeBlurAttribute',1,0);blur.data_type='FLOAT_VECTOR';blur.inputs['Iterations'].default_value=1;link(goal,blur.inputs['Value'])
 mix=node('ShaderNodeMix',2,1);mix.data_type='VECTOR';mix.inputs[0].default_value=.34 if inner else .63
 link(goal,mix.inputs[4]);link(blur.outputs['Value'],mix.inputs[5])
 gain=node('GeometryNodeInputNamedAttribute',2,-1);gain.data_type='FLOAT';gain.inputs['Name'].default_value='v5310_gain'
 delta=vec('SCALE',mix.outputs[1],gain.outputs[0],3,1)
 out=node('GeometryNodeSetPosition',4,2);link(node('NodeGroupInput',2,2).outputs[0],out.inputs[0]);link(delta,out.inputs['Offset']);link(out.outputs[0],node('NodeGroupOutput',5,2).inputs[0])
 mod.node_group=group;o.update_tag();C.view_layer.update()

def masks(sc,oo):
 activate(sc,171);dg=C.evaluated_depsgraph_get()
 objs=['Dress','0940']
 tr={n:tree(*geom(oo[n],dg))for n in ['0943','Seat','0937','Cascade','0938','0939','0953','0952','Dress']}
 def d(n):
  return np.array([tr[n].find_nearest(a)[3]for a in p])
 res={}
 for n in objs:
  p,f,mp=indexed(oo[n],dg);x,y,z=p.T;u=abs(x)
  if n=='Dress':
   c=sm(z,1112,1166)*sm(z,1376,1329)*(.47+.12*sm(u,23,7))
  else:
   c=.86*sm(z,1091,1175)*sm(z,1354,1301)*sm(u,157,119)
   c*=sm(d('0943'),3.6,26)*sm(d('Seat'),7,31)*sm(d('0937'),1.2,21)
   c*=sm(np.minimum(d('0938'),d('0939')),2.7,24)
   c*=sm(d('Dress'),51,23)
   c*=.32+.68*sm(np.minimum(d('Cascade'),np.minimum(d('0952'),d('0953'))),2.5,18)
  res[n]=(p,c)
 return res
def apply(sc,oo,src,calibrate=False):
 vals=masks(sc,oo)
 for n,target in [('Dress','0972'),('0940','Dress')]:
  c=vals[n][1] if calibrate else np.load(R10/'Tools'/('gain'+n+'.npy'))
  attach(oo[n],oo[target],c,n=='Dress')
 if calibrate:return vals
 activate(sc,0)
def test(sc,oo,frames):
 bad={n:[]for n in ['Dress','0940']}
 for f in frames:
  activate(sc,int(f));dg=C.evaluated_depsgraph_get()
  refs={n:tree(*geom(oo[n],dg))for n in ['0972','Cascade','0958','0937']}
  for n,others in [('Dress',['0972','0937','Cascade']),('0940',['0972','Dress','Cascade','0958'])]:
   v,t,mp=indexed(oo[n],dg);tr=tree(v,t);refs[n]=tr
   h=selfcheck(tr,t)
   if len(h):h=h[k.lens(v[t[h[:,0]]][:,:,None]-v[t[h[:,1]]][:,None]).min((1,2))>.0007]
   if len(h):bad[n].extend(t[h].ravel())
   for nn in others:
    h=hits(tr,refs[nn])
    if len(h):bad[n].extend(t[h[:,0]].ravel())
 return bad

def run(sc,oo,src):
 vals=apply(sc,oo,src,True)
 brief=[171,37,25,130,140,150,160,85,13,115,33,149,145,156,164,99]
 frames=brief;full=False
 for j in range(18):
  bad=test(sc,oo,frames)
  print('trial',j,len(frames),[len(l)for l in bad.values()],flush=True)
  if not any(bad.values()):
   if full:break
   frames=range(172);full=True;continue
  for n,hit in bad.items():
   if not hit:continue
   v,a=vals[n];inds=np.unique(hit)
   print(n,len(inds),v[inds].min(0).round(),v[inds].max(0).round(),flush=True)
   d=np.full(len(a),1.e6)
   for i in range(0,len(inds),70):
    d=np.minimum(d,k.lens(v[:,None]-v[inds[i:i+70]][None]).min(1))
   a*=1.-.48*np.exp(-.5*(d/(11 if n=='Dress' else 15))**2)
   attr(oo[n],'v5310_gain',a);oo[n].update_tag();C.view_layer.update()
  if j==9:frames=range(172);full=True
  for n,(p,a)in vals.items():np.save(R10/'Tools'/('gain'+n+'.npy'),a)
 for n,(p,a)in vals.items():np.save(R10/'Tools'/('gain'+n+'.npy'),a)
 activate(sc,171);print(calc(parts(oo,C.evaluated_depsgraph_get(),['0972','Dress','0940'])),flush=True)
 import seam539
 print('rays',seam539.ray_test(sc,oo),flush=True)
 import render538 as rr
 rr.dst=U10;rr.engine();rr.render(sc,'probe',[0,21,1,2,18])
if __name__=='__main__':run(*original())
