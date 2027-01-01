from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from start529 import *
from assembly import *
f=Path(args[0]) if args else ROOT/'Blender/V52.9-基石少女.blend'
load(f)
bundle={}
for i in B.images:
 if i.source not in ('FILE','TILED'):continue
 bundle[i.name]='packed' if i.packed_file or i.packed_files else bpy.path.abspath(i.filepath)
print('PACK',len(bundle),len([x for x in bundle.values()if x=='packed']),[v for v in bundle.values() if v!='packed'][:4])
print('LIB',len(B.libraries),'SCENES',len(B.scenes),'DEFAULT',C.scene.name)
info={}
for sc in B.scenes:
 k=sc['trial'];C.window.scene=sc;v8.inspect_links(sc)
 assert len(sc.objects)>120 and len(rigof(sc).data.bones)==156
 sc.frame_set(1);C.view_layer.update()
 u=ids(sc);metal=u['Metal']
 vv=coords(metal.data.vertices)
 bands=forge.labels(metal.data)
 if k=='C3+D3':base=vv.copy()
 else:
  diff=vv-base
  print('components',abs(diff[:,[0,2]]).max(),abs(diff[bands==0]).max(),np.abs(diff[np.isin(bands,[6,10])]).max(),flush=True)
  height=base[:,2]*1000-1326
  expected=.119*np.maximum(0,height)*curve529.ss(height/5)
  error=abs(diff[:,1]*1000-expected)
  print('residual max (mm)',float(error.max()))
  assert abs(diff[:,[0,2]]).max()<1e-6 and abs(diff[bands==0]).max()<1e-6 and error.max()<.0001
  assert 4.4<diff[:,1].max()*1000<4.5
  print(k,'rear',np.max(diff)*1000,'medal OK')
 data=read_meshes(sc,{'0943','0937','0938','0939','0940','0974'})
 def seams(sc):
  vs=read_meshes(sc,{'0943','0937','0938','0939','0940','0974'})
  return {a:vs[a][0]for a in vs}
 sc.frame_set(0);C.view_layer.update();v=seams(sc)
 xx={}
 for n in ['0937','0938','0939','0940']:
  for j in ['0943','0974']:
   ds=np.linalg.norm(v[j][:,None,:]-v[n][None,:,:],axis=2)
   ij=np.where(ds<.01)
   if len(ij[0]):xx[(n,j)]=ij
 res={}
 for frame in range(1,110):
  sc.frame_set(frame);C.view_layer.update();v=seams(sc)
  res[frame]=max(float(np.linalg.norm(v[n][q]-v[j][p],axis=1).max()) for (n,j),(p,q) in xx.items())
 info[k]={'pairs':{n+'_'+j:len(row[0])for (n,j),row in xx.items()},'max':max(res.values()),'dist':res}
 print('seams',k,info[k]['pairs'],info[k]['max'],flush=True)
if not args:dump(ROOT/'Audit'/'reopen.json',{'images':bundle,'seams':info})

