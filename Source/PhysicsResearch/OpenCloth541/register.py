import sys,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'Temp'))
import nedo_sim
nedo_sim.register()
assert hasattr(bpy.context.scene,'nedo_scene')
print('NeDO',bpy.app.version_string,nedo_sim.get_active_backend_status())
nedo_sim.unregister()
assert not hasattr(bpy.context.scene,'nedo_scene')