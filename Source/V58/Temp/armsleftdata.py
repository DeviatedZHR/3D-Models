from pathlib import Path
d=Path(__file__).resolve().parents[1]/'Tools'
exec((d/'base.py').read_text('utf8'))
for k in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(k))
sample(354);order,clips=perform(['probeArmsLeft']);physics(order,clips);sample(354);detail=126;meta={};exec(tool('guards'))
out={}
for i in [8,9,10,11,14,15,7,12,13,16,3,19,24]:
 sample(first+i)
 for k in ('0938','0943','0940','0939'):
  v,t=surface(k)
  out[k+str(i)]=v*1000;out['t'+k]=t
 np.savez(base/'Temp/armsleft.npz',**out)
 print(i,flush=True)
