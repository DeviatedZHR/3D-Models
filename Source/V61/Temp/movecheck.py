from pathlib import Path
exec(Path('V61/Tools/base.py').read_text('utf8'))
exec(tool('mesh'));exec(tool('move61'))
m=install_move61();print('OK',m['count'],flush=True)
for i in [0,32,49,88,98,107,121,141,164,194,201,215,222,242,266,320]:
 sample(first+i)
 arm=evaluate(ks);joint=lambda k:arm.matrix_world@arm.pose.bones['DEF-'+k].head
 def q(side):
  v=joint('Wrist.'+side)
  a=joint('UpperArm_1.'+side);e=joint('Forearm_1.'+side)
  return np.round(list(v)+[degrees((e-a).angle(v-e))],3).tolist()
 print(i,q('L'),q('R'),np.round((arm.matrix_world@arm.pose.bones['DEF-Head'].matrix@arm.pose.bones['DEF-Head'].bone.matrix_local.inverted()).to_euler('XYZ')[:],3).tolist(),flush=True)
# Inline geometry preflight on the active scene
code=Path('V61/Tools/check56.py').read_text('utf8')
import sys
sys.argv=['blender','--',str(path),'movecheck5',str(first+89),str(first+216),'1',str(first)]
exec(code.replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass'))
