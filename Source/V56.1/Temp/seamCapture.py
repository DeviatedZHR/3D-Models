import bpy,numpy as np, json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree as BV
from collections import Counter
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(next(Path('V56/Blender').glob('*.blend')).resolve()),load_ui=False,use_scripts=False)
s=next(scene for scene in bpy.data.scenes if scene.get('trial')=='B1');bpy.context.window.scene=s
keys=['0938','0939','0940','0943','0937','0972','Dress']
obj={k:next(o for o in s.objects if o.name.startswith('B1 / Dress' if k=='Dress' else 'K2 / '+k+'.') and not o.hide_render)for k in keys}
args=sys.argv[sys.argv.index('--')+1:]
if len(args)>1:
 exec((out.parent/'Tools/seam.py').read_text('utf8'));print(install_seam(s))
sample=[354,380,645,758,888,1013,1100]+list(range(1158,1427,int(args[0])))+list(range(1619,1891,int(args[0])))
a={};cnt=Counter()
for f in sample:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 v={};t={};trees={}
 for k in keys:
  m=obj[k].evaluated_get(dg).data
  p=v[k]=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel())
  tri=t[k]=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
  if k in keys[:4]:trees[k]=BV.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True)
  a[k+'t']=tri;a[k+str(f)]=p
 if f==354:
  print({k:len(v[k])for k in keys})
  for k in keys[:3]:
   d=np.linalg.norm(v[k][:,None]-v['0943'][None],axis=2);idx,jdx=np.where(d<1e-6)
   print('pin',k,len(idx),idx.tolist());a[k+'pin']=idx
 for k in keys[:3]:
  for i,j in trees[k].overlap(trees['0943']):
   u,w=t[k][i],t['0943'][j]
   if np.linalg.norm(v[k][u][:,None]-v['0943'][w][None],axis=-1).min()<1e-6:continue
   pair=k,tuple(u.tolist()),tuple(w.tolist())
   if not cnt[pair]:print('frame',f,k,u,w,'unpinned',np.setdiff1d(u,a[k+'pin']),'pos',np.round(v[k][u].mean(0)*1000,1),flush=True)
   cnt[pair]+=1
a['frames']=sample
print('COUNT',cnt)
np.savez(out/('seamSample'+(args[1] if len(args)>1 else '')+'.npz'),**a)
