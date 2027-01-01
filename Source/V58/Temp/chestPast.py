from pathlib import Path
import sys
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
exec(tool('chest'));install_chest(s)
text=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass')
fs=sorted(set(list(range(0,172,3))+list(range(180,863,8))+list(range(870,1891,10))+list(range(1900,2448,10))+list(range(2460,3740,11))+list(range(2691,2852,5))+[354,37,130,2810]))
text=text.replace('frames=list(range(int(a),int(b)+1,step))','frames='+str(fs))
sys.argv=['probe','--',str(path),'DchestPast',str(fs[0]),str(fs[-1]),'11','0']
ns={'__file__':str(base/'Tools/check56.py'),'__name__':'trial'}
exec(text,ns)
