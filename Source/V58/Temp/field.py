from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
for mod in ('mesh','sitting','stance','takes','xpbd','rig_physics'):exec(tool(mod))
sample(354)
order,clips=perform(args[3:]);physics(order,clips)
dat={}
for r in order:
 k=r['file']
 ix=[0,91,97,102,115,122,132] if 'Deep' in k else [0,18,25,30,40,50,58,68]
 for t in ix:
  sample(r['start']+t)
  for n in ['Dress','Trim','0940','0972','0943','0939','0938','0937']:
   ob=get(n);o=evaluate(ob)
   v,tr=surface(n)
   a=np.array(o.matrix_world)
   w=v@a[:3,:3].T+a[:3,3]
   dat[k+'_'+n+'_'+str(t)]=w
   if t==0:
    dat[n+'T']=tr
    attr=o.data.attributes.get('P1_garment')
    if attr:
     u=np.empty((len(v),3),'f');attr.data.foreach_get('vector',u.ravel())
     dat[n+'U']=u
     print(n,u.min(0),u.max(0),flush=True)
np.savez(base/('Temp/'+tag+'.npz'),**dat)
