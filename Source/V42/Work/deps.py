from pathlib import Path
import bpy,json,hashlib
p=Path(__file__).resolve().parent
rows=[]
for src in p.parent.glob('*.blend'):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 imgs=[i for i in bpy.data.images if i.source=='FILE']
 unpacked=[(i.name,i.users,i.filepath)for i in imgs if not i.packed_file and i.users>0]
 paths=[str(f)for f in bpy.utils.blend_paths(absolute=True,packed=False)if f and not Path(f).is_file()]
 weak=set()
 for col in bpy.data.bl_rna.properties:
  if col.type!='COLLECTION':continue
  for x in getattr(bpy.data,col.identifier):
   ref=getattr(x,'library_weak_reference',None)
   if ref:weak.add(str(bpy.path.abspath(ref.filepath)))
 rows.append(dict(weak=sorted(weak),unexplained=list(set(paths)-weak),name=src.name,scenes=len(bpy.data.scenes),images=len(imgs),unpacked=unpacked,missing=sorted(set(paths)),linked=[l.filepath for l in bpy.data.libraries],neutral=[hashlib.sha256(i.packed_file.data).hexdigest()for i in imgs if 'V42' in i.name and i.packed_file]))
(p.parent/'Review/deps.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False),'utf8')
print(str(rows)[:800])
