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
import hashlib
ops=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in cl.GAIN:
 for arg in ops:
  if arg.startswith(n+'='):cl.GAIN[n]=float(arg[len(n)+1:])
cl.apply(sc,oo,src)
for n in cl.GAIN: print(n,oo[n].modifiers[-1].name,flush=True)
w0=np.load(T7/'K2.npy',mmap_mode='r')
H=np.load(T7/'K2_coat.npz')
base={n:(w0[:,k.lab.tolist().index(n):k.lab.tolist().index(n)+len(oo[n].data.vertices)] if n!='0940' else H['p']) for n in cl.GAIN}
edges={}
for n,p in base.items():
 if n=='0940':e=k.edges(H['f'][0])
 else:e=k.edges(k.F[k.fl==n])-k.lab.tolist().index(n)
 l=k.lens(p[0,e[:,0]]-p[0,e[:,1]])
 mask=l>2
 if n in ('Dress','0940'):mask&=p[0,e,2].mean(axis=1)<1070
 edges[n]=e[mask],l[mask]
frames=range(172) if 'full'in ops else [0,13,24,37,85,104,105,111,119,120,121,125,126,129,130,134,139,140,147,150,152,155,159,160,163,166,171]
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
 if lg or f in (0,37,120,130,140,150,160,171):
  print('frame',f,round(time.time()-t0,1),lg,[(n,np.asarray(E[f][n])[[0,1,4,5,8]].round(3))for n in cl.GAIN],flush=True)
r=dict(label="V53.8 isolated garment pass on V53.7 K2. Excludes separate chest and knee passes. Re-evaluate combined master before publishing.",script_sha256=hashlib.sha256((R8/'Tools/cloth538.py').read_bytes()).hexdigest(),sample="Unique edges of F000 triangulated meshes. Rest length > 2 mm. For Dress and 0940, rest midpoint height < 1070 mm. Ratios per edge relative to F000. Power measured as mean square positive excess above 1.25 or below 0.75. Collision labels per case537.checks.",fields=['original_P99','original_peak','original_upper_power','original_lower_power','trial_P99','trial_peak','trial_upper_power','trial_lower_power','max_shift_mm'],summary={},issue_frames=[int(i)for i,t in E.items()if t['lg']],frames=E)
for n in cl.GAIN:
 a=np.array([t[n]for t in E.values()])
 s=r['summary'][n]=dict(peak_p99=a[:,[0,4]].max(0).tolist(),peak_ratio=a[:,[1,5]].max(0).tolist(),mean_upper_power=a[:,[2,6]].mean(0).tolist(),mean_lower_power=a[:,[3,7]].mean(0).tolist(),peak_worse_frames=[int(frames[t])for t in np.flatnonzero(a[:,5]>a[:,1]+.005)])
 print(n,s)
(R8/'Temp/clothAudit538.json').write_text(json.dumps(r,ensure_ascii=False),'utf8')

