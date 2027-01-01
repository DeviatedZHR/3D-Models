"""Subframe analysis of heel-strike transitions flagged by the original 2 mm test."""
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text('utf8'))
q=json.loads((base/'Audit/check-DW3.json').read_bytes())
out={}
for side,key in [('L','0962'),('R','0964')]:
 for i,row in enumerate(q['frames']):
  if row[side].get('slide',0)<=4:continue
  f=row['f'];foot=obj(key)
  def vertices(t):
   s.frame_set(int(t),subframe=t-int(t));update()
   ob=evaluate(foot);m=ob.data;v=np.empty((len(m.vertices),3),'f')
   m.vertices.foreach_get('co',v.ravel())
   M=np.array(ob.matrix_world);v=v@M[:3,:3].T+M[:3,3]
   v[:,2]-=q['floor_354_m'];return v*1000
  grid=np.linspace(f-1,f,33);v=np.stack([vertices(t) for t in grid])
  mask=(v[0,:,2]<=2)&(v[-1,:,2]<=2)
  xy=np.linalg.norm(v[0,mask,:2]-v[-1,mask,:2],axis=-1)
  def measure(th):
   a=v[:,:,2].min(1)<=th
   if not a.any():return None
   j=np.where(a)[0][0];k=v[j,:,2].argmin()
   return [float(grid[j]),float(np.linalg.norm(v[j,k,:2]-v[-1,k,:2]))]
  out[str(f)]=dict(side=side,samples=len(grid),median_mm=float(np.median(xy)),height_mm=v[:,:,2].min(1).tolist(),at_one_mm=measure(1.),at_floor=measure(0.),at_quarter_mm=measure(.25))
  print(f,side,out[str(f)]['median_mm'],measure(1.),measure(.25),measure(0.),flush=True)
(base/'Audit/contact.json').write_text(json.dumps(dict(source=hashlib.sha256(path.read_bytes()).hexdigest(),contacts=out),indent=1),'utf8')
