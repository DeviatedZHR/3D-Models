import bpy,collections,os
from pathlib import Path
base=Path(__file__).resolve().parent/'IndependentQA'
for f in base.glob('*.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
 files=set(bpy.utils.blend_paths(absolute=True,packed=False))
 refs=set()
 counts=collections.Counter()
 for p in bpy.data.bl_rna.properties:
  if p.type!='COLLECTION':continue
  for o in getattr(bpy.data,p.identifier,()):
   if o is None:continue
   ref=getattr(o,'library_weak_reference',None)
   if ref:refs.add(bpy.path.abspath(ref.filepath));counts[p.identifier]+=1
 print("file",f.name,len(files),"weak references",len(refs),counts)
 n=lambda s:os.path.normcase(os.path.normpath(bpy.path.abspath(s)))
 rem={n(x)for x in files}-{n(x)for x in refs}
 print("other",len(rem),[str(x)[:145]for x in sorted(rem)[:8]])
 print("nlinks",len([o for o in bpy.data.libraries]),"cache",len(bpy.data.cache_files))

