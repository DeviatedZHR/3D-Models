from pathlib import Path
A=Path(__file__).resolve().parent
def edit(n,func):
 p=A/n;p.write_text(func(p.read_text('utf8')),'utf8')
edit("eval13.py",lambda s:s.replace("key=lambda ob:bool(ob.get('waist13')));cut=0;sz=0;","key=lambda ob:2 if ob.get('waist13') else int(bool(ob.get('binding13'))));cut=0;sz=0;bs=0;bc=0;").replace("if ex.get('waist13'):cut=l;sz=len(q)","if ex.get('waist13'):cut=l;sz=len(q)\n    if ex.get('binding13'):bs=l;bc=len(q)").replace("waist_start=cut","binding_start=bs,binding_count=bc,waist_start=cut").replace(" if xv:\n  np.savez"," if xv:\n  print('extra',label,[e.name for e in extra],bs,bc,cut,sz,flush=True)\n  if label=='A1':assert sz>0 and bc>0 and bs+bc==cut\n  np.savez"))
edit('gl13.py',lambda s:s.replace("groups.setdefault(swatch('0943',False),[]).append(ef[~mask]+len(v))","inner=(ef.min(1)>=int(extra['binding_start']))&(~mask) if 'binding_start'in extra and int(extra['binding_count']) else np.zeros(len(ef),bool)\n            groups.setdefault(swatch('0943',False),[]).append(ef[~(mask|inner)]+len(v))\n            if inner.any():groups.setdefault(swatch('Dress',False),[]).append(ef[inner]+len(v))"))
edit('inspect13.py',lambda s:s.replace("if not ex.get('waist13'):continue","""if ex.get('binding13'):
   vp,fp=geom(ex,dg);bt=tree(vp,fp)
   for name in ['0972','0940']:
    q['binding_'+name]=len(hits(bt,tr[name]))
   q['binding_self']=len(selfcheck(bt,fp))
   if 'Facing' in o:q['binding_Facing']=len(hits(bt,tree(*geom(o['Facing'],dg))))
  if not ex.get('waist13'):continue""").replace("rows.append(q)","q['zDress']=float(obj['Dress'][0][:,2].min());q['z0940']=float(obj['0940'][0][:,2].min());rows.append(q)"))
edit('section13.py',lambda s:s.replace(" return geom\ndef trim", """  if tag=='A1':
   ad=np.load(T/'A1_extra.npz')
   ids=ad['f'][0];idx=int(ad['waist_start'])
   geom['lining']=ad['p'][:,idx:],ids[(ids>=idx).all(1)]-idx
 return geom
def trim"""))
edit('profile13.py',lambda s:s.replace("['short','安全裤','#955e9c',0]","['short','安全裤','#955e9c',0],['lining','腰衬','#dd8d23',1]"))
edit("detail13.py",lambda s:s.replace("if o.type=='MESH' and not o.hide_render","if o.type=='MESH' and not (j in [23,27] and (o.get('binding13') or o.get('waist13'))) and not o.hide_render"))

