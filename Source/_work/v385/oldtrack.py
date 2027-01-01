import bpy,json
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v/'motion.blend'),load_ui=False,use_scripts=False)
r=min(bpy.data.scenes,key=lambda x:x.name).objects['RIG_FEMEND']
arr=[[c.evaluate(f) for f in range(1092,1247)] for l in r.animation_data.action.layers for st in l.strips for g in st.channelbags for c in g.fcurves if 'IK-Foot.' in c.data_path and c.data_path.endswith('location')]
print(len(arr))
(v/'oldtrack.json').write_text(json.dumps(arr))
