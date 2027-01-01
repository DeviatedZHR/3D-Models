from pathlib import Path
import runpy
v=Path(__file__).resolve().parent
D=runpy.run_path(str(v/'sim.py'));s=D['load']();env=runpy.run_path(str(v.parent/'wind.py'))['config']()
print('end',s.frame_end,flush=True)
env['cached']=True
rep=D['apply'](s,env);print('RES',rep,flush=True)
import bpy
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(v/'cache.blend'),compress=False,relative_remap=False)

