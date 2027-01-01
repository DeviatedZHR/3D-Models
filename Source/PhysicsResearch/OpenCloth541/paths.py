from pathlib import Path
import bpy,collections,os
r=Path(__file__).resolve().parent
def snapshot(p):
 bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
 paths=collections.Counter(Path(t).name for t in bpy.utils.blend_paths(absolute=True,packed=False)if t and not Path(t).exists())
 weak=collections.Counter()
 for c in dir(bpy.data):
  a=getattr(bpy.data,c)
  if not isinstance(a,bpy.types.bpy_prop_collection):continue
  for obj in a:
   l=getattr(obj,'library_weak_reference',None)
   if l and not Path(bpy.path.abspath(l.filepath)).exists():weak[Path(l.filepath).name]+=1
 print('missing',paths.most_common(12),'weak',weak.most_common(12),'difference',list((paths-weak).items())[:10],len(bpy.data.libraries))
 return paths
a=snapshot(next((r.parents[1]/'基石少女-V54.1-定档').glob('*.blend')))
b=snapshot(r/'基石少女-V54.1-叠裙修正试验.blend')
print('new',b-a)