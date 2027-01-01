from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
from common49 import *
for role in ['game','master']:
 s=load(models/(role+'.blend'))
 o=next(o for o in s.objects if o.type=='MESH' and o.data.name.startswith('V35 · 回接肩缝'))
 p=np.array([v.co[:]for v in o.data.vertices])
 if role=='game':np.save(rig/'strip50.npy',p)
 else:print('diff',abs(p-np.load(rig/'strip50.npy')).max())
 print('INFO',o.name, o.data.shape_keys.name,[(k.name,k.value) for k in o.data.shape_keys.key_blocks][:13],[(ob.name,ob.data.shape_keys.name if ob.data.shape_keys else '-') for ob in bpy.data.objects if 'Game_0938' in ob.name])
 print('INFO',[(o.name,o.hide_render,o.hide_viewport) for o in bpy.data.objects if o.type=='ARMATURE'][:10])
