from pathlib import Path
exec((Path('D:/model/V60/Tools/base.py')).read_text('utf8').replace('Path(__file__).resolve().parents[1]',"Path('D:/model/V60')"))
exec(tool('hair60'))
objlist=[obj(k) for k in ('0538','0539','F1.SideLocks')]
def capture():
 vals={}
 for o in objlist:
  dg=evaluate(o)
  v=np.empty(len(dg.data.vertices)*3,'f')
  dg.data.vertices.foreach_get('co',v)
  vals[o.name]=v.reshape(-1,3)
 return vals
frames=[4451,4452,4497,4740,4741]
A={}
for f in frames:s.frame_set(f);update();A[f]=capture()
s.frame_set(354)
install=install_hair60()
print('peaks',sorted(set((v['peak_frame'],v['peak_deg'])for v in install['links'].values())),flush=True)
r={}
for f in frames:
 s.frame_set(f);update();b=capture();r[f]={}
 for o in objlist:
  diff=(b[o.name]-A[f][o.name])*1000
  l=np.linalg.norm(diff,axis=1)
  r[f][o.name]=[float(l.max()),float(np.percentile(l,95)),float(np.linalg.norm(diff.mean(0))),float(np.abs(b[o.name].max(0)-A[f][o.name].max(0)).max()*1000)]
 print(f,[round(v[0],3)for v in r[f].values()],flush=True)
(base/'Audit/hair-extremes.json').write_text(json.dumps(dict(config=install,mesh_max_p95_mean_bbox_mm=r),indent=1,ensure_ascii=False),'utf8')

