from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
exec(tool('mesh'))
for k in ['0940','0939']:
 for m in obj(k).modifiers:
  if m.name.startswith('T1 · '):m.show_viewport=False
out={}
for f in list(range(646,687,2))+[37,130,155,160,691,700,760,2844,2580,2610,2628,2650,3270,3848,3855,3865,3883,3900,4120,4180,4197,4200,4220,3950,4300]:
 sample(f)
 v,t=surface('0940');a,_=surface('0939')
 ob=evaluate(obj('0972'))
 body,_=surface('0972')
 dg=bpy.context.evaluated_depsgraph_get()
 rig=ks.evaluated_get(dg)
 hands=[rig.pose.bones['DEF-Wrist.'+s].head.z for s in 'LR']
 vals=[v[321,1]-v[2089,1],v[230,2]-v[2089,2],v[80,2]-v[2089,2],v[105,1]-v[54,1],np.linalg.norm(v[54]-v[953]),np.linalg.norm(v[133]-v[139]),a[161,2]-a[745,2],a[161,1]-a[745,1],a[:,2].max(),body[6080,2],*hands]
 out[f]=np.round(np.array(vals)*1000,2).tolist()
print('done')
(base/'Temp/keyposes.json').write_text(json.dumps(out,indent=1),'utf8')
