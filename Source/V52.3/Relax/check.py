"""Read-only V52.3 fit checks. Run with Blender on a finished compressed project archive."""
import sys, json, bpy, itertools
import numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from relax import meshes, audit
args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
path=Path(args[0]).resolve() if args else D.parent/'Blender'/'V52.3-基石少女.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
sources={s['trial']:s for s in bpy.data.scenes if 'trial' in s}
ledger=json.loads((D/'audit.json').read_bytes())
def inspect(key):
 sc=sources[key]
 bpy.context.window.scene=sc
 sc.frame_set(1)
 bpy.context.view_layer.update()
 rigs=[ob for ob in sc.objects if ob.type=='ARMATURE']
 assert len(rigs)==1 and len(rigs[0].pose.bones)==156,key
 rig=rigs[0]
 for obj in sc.objects:
  if obj.type!='MESH':continue
  for md in obj.modifiers:
   if md.type=='ARMATURE':assert md.object==rig,(key,obj.name)
 return meshes(sc),rig
used=set()
for k,row in ledger.items():
 a,base=inspect('A'+k)
 r,rig=inspect('R'+k)
 assert set(r)==set(a) and rig!=base and rig not in used
 used.add(rig)
 for n,expected in row['bones'].items():
  actual=np.asarray(rig.pose.bones[n].head)*1000
  assert np.max(np.abs(np.array(expected)-actual))<.01,(k,n)
 orig=audit(a);curr=audit(r)
 new=set(curr)-set(orig)
 critical=['0937','0938','0939','0940','0941','0942','0972','Dress']
 for n in critical:assert n+'/'+n not in curr,(k,n)
 assert not new,(k,sorted(new))
 for n,(p,f) in r.items():assert np.array_equal(f,a[n][1]),(k,n)
 print(k,'verified',len(r),'meshes, no newly intersecting focus pairs',flush=True)
print('Checked',len(used),'relaxed scenes')

