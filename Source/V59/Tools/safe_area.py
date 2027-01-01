"""Evaluate head coverage in the portrait and moving extremities in the wide shot."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
meta=json.loads((base/('Audit/build-'+tag+'.json')).read_bytes())
assert meta['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
views=meta['cameras'];items={}
for k in ['0010','0538','0539','0972','0935','0936','0941','0942','0959','0960','0961','0962','0963','0964','0612','0635','0658','0681','0704','0729','0752','0775','0798','0821']:
 items[k]=obj(k)
items['locks']=next(o for o in s.objects if o.name.startswith('K2 / F1.SideLocks'))
pts={}
for f in range(first,first+528):
 s.frame_set(f);update()
 cams={}
 for v,name in views.items():
  co=evaluate(bpy.data.objects[name])
  M=np.asarray(co.matrix_world.inverted(),float)
  cams[v]=(M[:3,:3],M[:3,3],co.data.lens*960/36)
 box={v:np.full(4,1.e8) for v in cams}
 for k,o in items.items():
  ob=evaluate(o);verts=ob.data.vertices
  xyz=np.empty(len(verts)*3,np.float32);verts.foreach_get('co',xyz)
  M=np.asarray(ob.matrix_world,float);x=xyz.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  for v,(q,t,scale)in cams.items():
   if v=='face' and k not in ('0010','0538','0539','locks'):continue
   a,b,c=(x@q.T+t).T
   X=scale*a/(-c);Y=scale*b/(-c)
   box[v]=np.minimum(box[v],np.array([360+X.min(),360-X.max(),480-Y.max(),480+Y.min()]))
 pts[str(f)]={k:z.round(3).tolist()for k,z in box.items()}
 if (f-first)%100==0:print(f,pts[str(f)],flush=True)
out=dict(source=meta['sha256'],size=[720,960],reference=list(items),directions=['left','right','top','bottom'],frames=pts,minimum={})
for v in views:
 x=np.array([p[v]for p in pts.values()])
 out['minimum'][v]=dict(pixels=x.min(0).tolist(),frame=(first+x.argmin(0)).tolist())
print('minimum',out['minimum'],flush=True)
(base/'Audit/framing.json').write_text(json.dumps(out,indent=1),'utf8')
