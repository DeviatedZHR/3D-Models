from pathlib import Path
exec((Path(__file__).resolve().parents[1]/'Tools/base.py').read_text('utf8'))
exec(tool('mesh'))
sample(354)
j=json.loads((base/'Audit/check-T1.json').read_bytes())
ff=set()
for rr in j['frames']:
 if any(k.startswith(('0941/','0942/','0940/Hand')) for k in rr['hits']):
  ff.update([rr['f']+i for i in (-1,0,1)])
keys=['0941','0942','0612','0658','0729','0775','0940','0972']
tri={k:surface(k)[1]for k in keys}
for f in sorted(ff):
 sample(f)
 trees={}
 for k in keys:
  ob=evaluate(get(k));v=np.empty((len(ob.data.vertices),3),'f')
  ob.data.vertices.foreach_get('co',v.ravel())
  m=np.array(ob.matrix_world)
  trees[k]=bvh(v@m[:3,:3].T+m[:3,3],tri[k])
 for k,l in [('0941','0729'),('0941','0775'),('0942','0612'),('0942','0658'),('0940','0972')]:
  c=len(trees[k].overlap(trees[l]))
  if c:print(f,k,l,c,flush=True)
print('tested',len(ff),flush=True)
