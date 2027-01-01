from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
for mod in ('mesh','sitting','stance','takes','xpbd','rig_physics'):exec(tool(mod))
sample(354)
order,clips=perform(args[3:]);physics(order,clips)
if detail:sample(354);exec(tool('guards'))
data={};frames=[354,37,130,691,2802,2600]+list(range(3750,order[-1]['end']+1))
for i,f in enumerate(frames):
 sample(f)
 for n in ['0940','0943','0939','0937','0972','Dress']:
  v,t=surface(n)
  if i==0:data['t'+n]=t;data['v'+n]=[]
  data['v'+n].append(v.astype('f'))
 if i%24==0:print(f,flush=True)
np.savez(base/('Temp/'+tag+'.npz'),frames=frames,**data)
