import bpy,sys
from pathlib import Path
R8=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path[:0]=[str(R8/'Tools'),str(R8.parent/'V53.7/Tools')]
from case537 import *
bpy.ops.wm.open_mainfile(filepath=str(next((R7/'Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='K2')
activate(sc,0);oo=ids(sc);src=next(o for o in sc.objects if o.type=='ARMATURE'and len(o.data.bones)>700)
import cloth538 as cl
ops=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in cl.GAIN:
 for arg in ops:
  if arg.startswith(n+'='):cl.GAIN[n]=float(arg[len(n)+1:])
cl.apply(sc,oo,src)
for n in cl.GAIN: print(n,oo[n].modifiers[-1].name,flush=True)
w0=np.load(T7/'K2.npy',mmap_mode='r')
H=np.load(T7/'K2_coat.npz')
base={n:(w0[:,k.lab.tolist().index(n):k.lab.tolist().index(n)+len(oo[n].data.vertices)] if n!='0940' else H['p']) for n in cl.GAIN}
edges={};loc={}
for n,p in base.items():
 if n=='0940':e=k.edges(H['f'][0])
 else:e=k.edges(k.F[k.fl==n])-k.lab.tolist().index(n)
 l=k.lens(p[0,e[:,0]]-p[0,e[:,1]])
 mask=l>2
 if n in ('Dress','0940'):mask&=p[0,e,2].mean(axis=1)<1070
 edges[n]=e[mask],l[mask];loc[n]=[]
r=json.loads((R8/'Audit/cloth538.json').read_text());frames=sorted(set(sum([s['peak_worse_frames'] for s in r['summary'].values()],[])+[121,120,130,37,160,171]))
E={};t0=time.time()
for f in frames:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 err,tri,lg=checks(parts(oo,dg,std+['0972','0959','0960','0961','0963','0958','0954','0000']),True)
 E[f]=dict(lg=lg)
 for n in cl.GAIN:
  p=indexed(oo[n],dg)[0];q=base[n][f]
  e,L=edges[n]
  def m(x):
   r=k.lens(x[e[:,0]]-x[e[:,1]])/L
   return [round(float(v),6) for v in [np.percentile(r,99),r.max(),np.mean(np.maximum(r-1.25,0)**2),np.mean(np.maximum(0.75-r,0)**2)]]
  E[f][n]=m(q)+m(p)+[float(k.lens(p-q).max())]
  r0=k.lens(q[e[:,0]]-q[e[:,1]])/L
  r=k.lens(p[e[:,0]]-p[e[:,1]])/L
  j=r.argmax()
  if r[j]>r0.max()-.03 and r[j]>1.5:loc[n].append((f,e[j].tolist(),float(r[j]),float(r0[j]),base[n][0,e[j]].tolist()))
 if lg or f in (0,37,120,130,140,150,160,171):
  print('frame',f,round(time.time()-t0,1),lg,[(n,np.asarray(E[f][n])[[0,1,4,5,8]].round(3))for n in cl.GAIN],flush=True)
(R8/'Temp/clothpeak.json').write_text(json.dumps(loc,ensure_ascii=False),'utf8')

