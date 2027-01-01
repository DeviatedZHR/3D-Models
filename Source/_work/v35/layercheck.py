from pathlib import Path
import bpy,sys,json,runpy,numpy as np
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
qa=runpy.run_path(str(v/'layer.py'))['qa'](s)
assert qa['self_pairs']+qa['skin_pairs']+qa['nonmanifold_edges']+sum(qa['cloth_pairs'].values())==0
assert qa['coverage_hits']==qa['coverage_total']
(v/'garment.json').write_text(json.dumps(qa,default=float,indent=1),'utf8')
print('LAYER PASS')
