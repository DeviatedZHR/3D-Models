from pathlib import Path
import sys,json,os
os.environ['OPENBLAS_NUM_THREADS']='1'
sys.dont_write_bytecode=True
R=Path(__file__).resolve().parents[1];U5=R/'Temp';H=R.parent/'V53.3';A5=R/'Audit'
sys.path.insert(0,str(H/'Tools'))
from core533 import *
source535=H/'Blender/V53.3-基石少女.blend'
target535=R/'Blender/基石少女-V53.5-人体与适衣.blend'
def loadS():
 bpy.ops.wm.open_mainfile(filepath=str(source535),load_ui=False)
 sc=next(s for s in B.scenes if s['trial']=='S1')
 activate(sc,0)
 return sc
if __name__=='__main__':
 s=loadS();g=ids(s);a=rigof(s);print([(u.name,len(u.objects),u.frame_end)for u in B.scenes]);print('rig',a.name,a.matrix_world,len(a.data.bones));print('cameras',s.camera.name)
 for k in ['0009','0010','0538','0540','0613','0845','0937','0938','0940','0941','0943','0948','0959','0961','0972','0973','Dress','Metal']:
  o=g[k];m=o.data
  print(k,o.name,len(m.vertices),str([x.name for x in m.materials])[:65],o.parent and o.parent.name,[(z.type,z.show_viewport,z.show_render)for z in o.modifiers],len(m.shape_keys.key_blocks) if m.shape_keys else 0,o.hide_render)
  if k in ['0972','Dress']:print(o.matrix_world, [b.name for b in m.shape_keys.key_blocks][:10] if m.shape_keys else '')
 print('extra',[(ob.name,ob.type)for ob in s.objects if ob.type=='MESH' and ob not in g.values()][:10])
