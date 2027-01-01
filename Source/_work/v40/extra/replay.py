"""Optional geometry-only replay of historical secondary test inputs."""
import bpy,runpy,json,sys,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent;d=runpy.run_path(str(p/'drive.py'))
def op(t):
 bpy.ops.wm.open_mainfile(filepath=str(p/(t+'_fixture.blend')),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;return s
s=op('turn')
d['repair'](s,701,782,'replay_turn')
d['dump'](s,701,782,'replay_left')
src=(p/'load_seat.py').read_text('utf8')
src=src[src.index("B=s.objects"):src.index("s.frame_set(911)")]
P=p;a,b=911,964;s=op('seat');s.frame_set(a);bpy.context.view_layer.update()
exec(src)
src=(p/'recheck.py').read_text('utf8').replace("lapbase.blend","seat_fixture.blend").replace("score_","replay_score_").replace("'sit'","'replay_sit'")
src=src[:src.index(" bpy.context.preferences")]
sys.argv=['compat','--','J','full']
exec(src,{'__file__':str(p/'recheck.py')})
for t in ('left','sit'):
 print(t,np.max(abs(np.load(p/('replay_'+t+'.npz'))['mat']-np.load(p/(t+'.npz'))['mat'])))

