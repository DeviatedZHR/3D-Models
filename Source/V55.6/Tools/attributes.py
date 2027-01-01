from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'));exec(tool('mesh'))
for k in ('Dress','Trim','0940','Cascade','Middle','Turn','0953'):
 m=get(k).data;v,t=surface(k)
 print(k,len(m.vertices),len(v),[t.name for t in evaluate(get(k)).data.attributes if t.data_type=='FLOAT_VECTOR'],flush=True)
 if len(v)==len(m.vertices):
  r=np.array([e.co for e in m.vertices]);print(np.percentile(np.linalg.norm(v-r,axis=1),[0,50,95,100]),flush=True)
