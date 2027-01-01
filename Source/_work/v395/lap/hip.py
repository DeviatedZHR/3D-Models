import numpy as np,bpy
from pathlib import Path
def install(s,ctrl,r):
 p=Path(__file__).resolve().parent
 data=np.load(p/'thigh.npz');X,scale,W,delta=[data[k]for k in ('X','scale','W','delta')]
 def fc(f,expr,params):
  d=f.driver
  for i,(o,t) in enumerate(params):
   v=d.variables.new();v.type='SINGLE_PROP';v.name='p'+str(i);v.targets[0].id=o;v.targets[0].data_path=t
  d.type='SCRIPTED';d.expression=expr
  assert len(expr)<250 and d.is_simple_expression,expr
 def add(n,exp,params):
  ctrl[n]=0.;path='["'+n+'"]';fc(ctrl.driver_add(path),exp,params);return (ctrl,path)
 a=add('angle39','(p0+p1)*.5',[(ctrl,'["eL"]'),(ctrl,'["eR"]')])
 values=[a,(r,'pose.bones["TORSO-Spine"].rotation_quaternion[1]'),(r,'pose.bones["FK-Spine"].rotation_quaternion[1]')]
 def kval(i,v):
  return add('kr'+str(i),'exp(-('+'+'.join(f'pow((p{q}-({f:.6f}))/{sc:.5f},2)' for q,(f,sc)in enumerate(zip(v,scale)))+'))',values)
 nodes=[kval(i,v)for i,v in enumerate(X)]
 cols=[]
 for i,col in enumerate(W.T):
  terms=[]
  for j in range(0,len(nodes),12):
   b=nodes[j:j+12]
   terms.append(add('p'+str(i)+'x'+str(j),'+'.join(f'p{k}*({v:.7g})'for k,v in enumerate(col[j:j+len(b)])),b))
  cols.append(add('pose39_'+str(i),'max(-1,min(1,'+'+'.join('p'+str(k) for k in range(len(terms)))+')) if frame>=701 else 0',terms))
 offset=0
 for n in ('挂颈内裙','侧裙','钴蓝','下摆'):
  o=next(o for o in s.objects if o.name.startswith('31 · '+n))
  base=o.data.shape_keys.key_blocks[0]
  V=np.empty((len(base.data),3),'f');base.data.foreach_get('co',V.ravel())
  for i,c in enumerate(cols):
   k=o.shape_key_add(name='39.5 · 屈髋接触 %02d'%i,from_mix=False);k.slider_min=-1.;k.slider_max=1.
   k.data.foreach_set('co',np.ascontiguousarray(V+delta[i,offset:offset+len(V)],'f').ravel())
   fc(k.driver_add('value'),'p0',[c])
  offset+=len(V)
  o.data.shape_keys.update_tag();o.data.update()
 ctrl.update_tag()

