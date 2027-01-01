from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
for k in ('mesh','stance','sitting','takes','xpbd','rig_physics'):exec(tool(k))
sample(354)
order,clips=perform(['probeArmsHigh','probeArmsReach'])
physics(order,clips)
sample(354)
mon=['0939','0943','0940','0972']
meta={}
for k in mon:
 o=get(k)
 print(k, o.matrix_world,flush=True)
 print('refs',[(m.name,[n.inputs['Object'].default_value.name for n in m.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs['Object'].default_value])for m in o.modifiers if m.type=='NODES' and m.name.startswith(('Q1','S1','R1'))])
 f,t=surface(k)
 meta['t'+k]=t
fset=[354,37,130,2802,390,160,1773,2410]+list(range(3750,3878))
meta['frames']=np.array(fset)
for f in fset:
 sample(f)
 for k in mon:
  v,t=surface(k)
  meta.setdefault(k,[]).append(v)
 if f in (3768,3780,3851,3865):np.savez(base/'Temp/armscache-now.npz',**meta)
 if f%10==0:print(f,flush=True)
np.savez(base/'Temp/armscache.npz',**meta)
