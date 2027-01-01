"""Recheck requested movement extrema and transitions. Never used to drive the rig."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
assert mode=='test'
for module in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(module))
sample(354)
kinds=args[3:]
order,clips=perform(kinds)
meta=dict(order=order)
meta['sim']=physics(order,clips);sample(354)
if detail:exec(tool('guards'))
times=[]
for k,row in zip(kinds,order):
 if k.startswith('foldDeep'):ix=[79,88,92,98,102,109,113,120,125,133,140]
 elif k.startswith('foldTest'):ix=[24,31,38,43,49,54]
 elif k.startswith('fold'):ix=[20,25,29,30,31,32,39,44,47,50,52,55,58,62,65,68,71]
 elif 'Reach' in k:ix=[9,10,11,13,15,16,17,18,19,22,25,26,29,32,34]
 elif 'High'in k:ix=[15,17,21,22,24,27,29,33,40,47,48,49,51,53,55,58,60]
 else:ix=[0]
 times+=[row['start']+x for x in ix]
text=tool('check56').replace('bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)','pass').replace('frames=list(range(int(a),int(b)+1,step))','frames='+str(times))
sys.argv=['probe','--',str(path),tag,str(times[0]),str(times[-1]),'1']+[str(q['start']) for q in order]
ns={'__file__':str(base/'Tools/check56.py'),'__name__':'trial'}
exec(text,ns)
