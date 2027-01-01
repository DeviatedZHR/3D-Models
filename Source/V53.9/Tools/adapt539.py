from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base539 import *
import cloth538 as cl
def tune(sc,oo,src,frames,save):
 activate(sc,0)
 def props(n):
  o=oo[n];p=indexed(o,C.evaluated_depsgraph_get())[0]
  vals={}
  for key in (['V539_w'] if n=='Dress' else ['V539_w','V539b_w','V539_d']):
   a=np.empty(len(p) if key[-1]=='w'else p.shape,'f')
   o.data.attributes[key].data.foreach_get('value' if a.ndim==1 else 'vector',a.ravel());vals[key]=a
  return p,vals
 records={n:props(n) for n in ['Dress','0940']}
 val={n:np.ones(len(p)) for n,(p,d)in records.items()}
 def assign(n):
  for key,v in records[n][1].items():
   if v.ndim==1:cl.attr(oo[n],key,v*val[n])
   else:cl.attr(oo[n],key,v*val[n][:,None],'FLOAT_VECTOR')
  oo[n].update_tag()
 if 'first' in sys.argv:
  p=records['0940'][0];val['0940']*=1-(1-sm(p[:,2],1149,1187))*sm(p[:,0],10,44)*sm(-p[:,1],15,60)
  assign('0940')
 for step in range(10):
  ids={n:[]for n in records}
  for f in frames:
   activate(sc,f);dg=C.evaluated_depsgraph_get()
   t0=tree(*geom(oo['0972'],dg))
   dr=tree(*geom(oo['Dress'],dg))
   ca=tree(*geom(oo['Cascade'],dg))
   for n in records:
    p,t,mp=indexed(oo[n],dg);tr=tree(p,t)
    h=selfcheck(tr,t)
    if len(h):
     h=h[k.lens(p[t[h[:,0]]][:,:,None]-p[t[h[:,1]]][:,None]).min((1,2))>.0005]
     if len(h):ids[n].extend(t[h].ravel())
    for u in ([t0] if n=='Dress' else [dr,t0,ca]):
     h=hits(tr,u)
     if len(h):ids[n].extend(t[h[:,0]].ravel())
  if not any(ids.values()):break
  for n,ind in ids.items():
   if not ind:continue
   p=records[n][0];i=np.unique(ind)
   print('adapt',step,n,len(i),p[i].min(0).round(),p[i].max(0).round(),flush=True)
   dist=k.lens(p[:,None]-p[i][None]).min(1)
   val[n]*=1.-.29*np.exp(-.5*(dist/(14 if n=='Dress'else 16))**2)
   assign(n)
  C.view_layer.update()
 print('step',step,flush=True)
 if save:
  for n in val:np.save(R9/'Tools'/('reserve'+n+'.npy'),val[n])
  activate(sc,171)
  bpy.ops.wm.save_as_mainfile(filepath=str(p9),compress=True)
if __name__=='__main__':
 s,oo,src=begin(p9,'W2')
 tune(s,oo,src,[123,145,149,150,153,156,157,158,161,164,171,25,37,130],True)

