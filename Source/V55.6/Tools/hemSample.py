from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
exec(tool('mesh'))
m=evaluate(obj('0972')).data
group=[max(((g.weight,obj('0972').vertex_groups[g.group].name) for g in v.groups if obj('0972').vertex_groups[g.group].name.startswith('DEF-')),default=(0,'?'))[1] for v in m.vertices]
d={'group':np.array(group)}
fs=[354]+list(range(546,620,2))+list(range(646,671,2))+[701]+list(range(730,761,2))
for f in fs:
 sample(f)
 for k in ('0972','Dress','Trim','0940','Cascade'):
  v,t=surface(k);d[k+str(f)]=v.astype('f');d[k+'t']=t
d['fs']=np.array(fs)
np.savez(base/'Temp/hem.npz',**d)
