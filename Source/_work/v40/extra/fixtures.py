"""Geometry-only dependency snapshots of isolated supplementary tests. Never the production model."""
import bpy,runpy
from pathlib import Path
p=Path(__file__).resolve().parent
for fname,source in [('seat_fixture',p/'lapbase.blend'),('turn_fixture',p.parents[1]/'v395/arm/hold/final_turnleft.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 # Keep mesh data for every object in 01. Omit texture binaries since these separate files are never used to render.
 for o in s.objects:
  if o.type=='MESH':o.data.materials.clear()
 bpy.data.libraries.write(str(p/(fname+'.blend')),{s},fake_user=True,compress=True)

