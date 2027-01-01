from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import fit539 as fit
import cloth538 as cl
def solve(s,oo,src,n,ref,frames):
 activate(s,0);o=oo[n];dg=C.evaluated_depsgraph_get()
 p,d,w=fit.field(o,tree(*geom(oo[ref],dg)),n=='Dress',geom(oo['0943'],dg))
 o['v539ref']=oo[ref].name
 fit.setfield(o,d,oo[ref] if n=='Dress'else None,w)
 o.update_tag();C.view_layer.update()
 val=w*0+1
 ref1=[ref] if n=='Dress' else [ref,'0972']
 for j in range(16):
  ids2=[];ct=0;av=[]
  for f in frames:
   activate(s,f);dg=C.evaluated_depsgraph_get()
   v,t,mp=indexed(o,dg);tr=tree(v,t)
   h=selfcheck(tr,t)
   if len(h):
    h=h[k.lens(v[t[h[:,0]]][:,:,None]-v[t[h[:,1]]][:,None]).min((1,2))>.0008]
   if len(h):ids2.extend(t[h].ravel());ct+=len(h)
   for other in ref1:
    u=tree(*geom(oo[other],dg));h=hits(tr,u)
    if len(h):ids2.extend(t[h[:,0]].ravel());ct+=len(h)
  if not ids2:break
  ids2=np.unique(ids2);print(n,j,ct,len(ids2),p[ids2].min(0).round(),p[ids2].max(0).round(),flush=True)
  dis=np.full(len(p),1e8)
  for ii in range(0,len(ids2),50):
   dis=np.minimum(dis,k.lens(p[:,None]-p[ids2[ii:ii+50]][None]).min(1))
  val*=1-(.13 if n=='Dress' else .18)*np.exp(-.5*(dis/(10 if n=='Dress'else 14))**2)
  cl.attr(o,'V539_d',d*.001*val[:,None],'FLOAT_VECTOR');cl.attr(o,'V539_w',w*val);o.update_tag();C.view_layer.update()
 print('final',n,j,'min',val.min(),flush=True)
 np.save(R9/'Tools'/('pad'+n+'.npy'),val)
if __name__=='__main__':
 s,oo,src=get()
 import seam539
 seam539.apply(s,oo,src)
 import pose539;pose539.apply(s,oo,src)
 fit.apply(s,oo,src)
 oo['0940'].modifiers.remove(oo['0940'].modifiers[-1])
 frames=[171,37,25,130,140,160,85,14,114,33]
 for n,ref in [('0940','Dress')]:
  solve(s,oo,src,n,ref,frames)
 for f in frames:
  e,t,l=chk(s,oo,f)
  print(f,l,flush=True)
  if f==171: print(calc(parts(oo,C.evaluated_depsgraph_get(),['0972','Dress','0940'])),metrics(t)[:7],flush=True)
 import render538 as rr
 rr.dst=U9;rr.engine();rr.render(s,'fine',[12,0,21,1,18,11,2])
