from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import fit539 as fit,cloth538 as cl
def field(o):
 p,t,mp=indexed(o,C.evaluated_depsgraph_get())
 x,y,z=p.T;ax=abs(x)
 w=sm(z,1113,1176)*sm(z,1345,1295)*(sm(-y,61,99)+.50*sm(y,20,56))*sm(ax,144,99)
 return p,p*0,.63*w
def add(o,oo,p,d,w):
 o['v539ref']=oo['Dress'].name
 a=np.empty_like(p,dtype='f');b=np.empty(len(p),'f')
 o.data.attributes['V539_d'].data.foreach_get('vector',a.ravel());o.data.attributes['V539_w'].data.foreach_get('value',b)
 fit.setfield(o,d,oo['Dress'],w)
 cl.attr(o,'V539_d',a,'FLOAT_VECTOR');cl.attr(o,'V539_w',b)
 g=o.modifiers[-1].node_group
 for n in g.nodes:
  if n.type=='MATH' and n.operation=='SUBTRACT':n.inputs[1].default_value=.00225
  if n.type=='MATH' and n.operation=='MINIMUM':n.inputs[1].default_value=.016
  if n.bl_idname=='GeometryNodeInputNamedAttribute':
   a=n.inputs['Name'];a.default_value=a.default_value.replace('539','539b')
 g.name='V53.9 · 覆面余量'
 cl.attr(o,'V539b_d',d,'FLOAT_VECTOR');cl.attr(o,'V539b_w',w)
 o.update_tag();C.view_layer.update()
def apply(s,oo,src):
 activate(s,0);o=oo['0940'];p,d,w=field(o)
 # separate field after registered motion to avoid sharing source weights
 temp={a.name:None for a in o.data.attributes}
 add(o,oo,p,d,w*np.load(R9/'Tools'/'finish.npy'))
def run():
 import seam539,pose539
 s,oo,src=get();pose539.apply(s,oo,src);seam539.apply(s,oo,src);fit.apply(s,oo,src)
 o=oo['0940'];p,d,w=field(o);add(o,oo,p,d,w)
 frames=[171,37,25,130,140,160,85,14,114,33]
 val=w*0+1.
 for j in range(11):
  ids2=[];ct=0
  for f in frames:
   activate(s,f);dg=C.evaluated_depsgraph_get()
   v,t,mp=indexed(o,dg);tr=tree(v,t)
   h=selfcheck(tr,t)
   if len(h):
    h=h[k.lens(v[t[h[:,0]]][:,:,None]-v[t[h[:,1]]][:,None]).min((1,2))>.0008]
   if len(h):ids2.extend(t[h].ravel());ct+=len(h)
   for other in ['Dress','0972']:
    u=tree(*geom(oo[other],dg));h=hits(tr,u)
    if len(h):ids2.extend(t[h[:,0]].ravel());ct+=len(h)
  if not ids2:break
  ids2=np.unique(ids2);print(j,ct,len(ids2),p[ids2].min(0).round(),p[ids2].max(0).round(),flush=True)
  dis=np.full(len(p),1e8)
  for ii in range(0,len(ids2),50):
   dis=np.minimum(dis,k.lens(p[:,None]-p[ids2[ii:ii+50]][None]).min(1))
  val*=1-.43*np.exp(-.5*(dis/12)**2)
  cl.attr(o,'V539b_w',w*val);o.update_tag();C.view_layer.update()
 np.save(R9/'Tools'/'finish.npy',val)
 print('min',val.min(),flush=True)
 for f in [171,37,130,160]:
  e,t,l=chk(s,oo,f)
  print(f,l,flush=True)
  if f==171: print(calc(parts(oo,C.evaluated_depsgraph_get(),['0972','Dress','0940'])),metrics(t)[:7],flush=True)
 import render538 as rr
 rr.dst=U9;rr.engine();rr.render(s,'br',[0,21,1,18])
if __name__=='__main__':run()
