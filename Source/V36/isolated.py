import bpy,hashlib,sys
from pathlib import Path
p=Path(__file__).resolve().parent
path=p/'master.blend'
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
s=bpy.context.scene
print(s.name,s.frame_current,s.frame_end,flush=True)
assert s.name.startswith('01')and s.frame_current==1 and s.frame_end==385
bpy.ops.file.report_missing_files()
R=s.objects['RIG_FEMEND']
assert R.animation_data.action and len(bpy.data.libraries)==0
assert len([o for o in s.objects if o.name.startswith('31 · ')and any(m.type=='ARMATURE'and m.show_viewport and m.show_render and m.object==R for m in o.modifiers)])==31
for f in (1,55,85,149,169,207,245,345,369,385):
 s.frame_set(f)
 e=s.objects['银发 · 11 主体 / 颞侧 / 后颈'].data.shape_keys.key_blocks['36 · 肩上发尾让位.L'].value
 print(f,'tip',e,'Wrist.L',R.pose.bones['DEF-Wrist.L'].head[:],flush=True)
 if f in [1,385]:assert e==0.
 if f==55:assert e>.99
print('REOPENED',hashlib.sha256(path.read_bytes()).hexdigest())