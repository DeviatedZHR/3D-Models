from pathlib import Path
import sys
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
meta={}
exec(tool('mesh'))
sample(354)
exec(tool('guards'))
times=sorted(set(list(range(0,173,3))+list(range(620,732))+list(range(730,863,3))+list(range(1158,1427,8))+list(range(2542,2852,6))+list(range(3125,3321,8))))
text=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass').replace('frames=list(range(int(a),int(b)+1,step))','frames='+str(times))
sys.argv=['probe','--',str(path),tag,str(times[0]),str(times[-1]),'1']
ns={'__file__':str(base/'Tools/check56.py'),'__name__':'trial'}
exec(text,ns)
