"""Read-only export of the signed V54.1 B1 evaluations. No save operation."""
from pathlib import Path
import bpy,hashlib,numpy as np,time
root=Path(__file__).resolve().parent
import sys,csv
sys.path.insert(0,str(root))
import verify as m
from pose import displace
p=root/'基石少女-V54.1-叠裙修正试验.blend'
sha=hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(s for s in bpy.data.scenes if s.get('trial')=='B1')
bpy.context.window.scene=s
names={'out':'K2 / 0940.','in':'B1 / Dress','body':'K2 / 0972.','short':'K2 / 0973.','side':'K2 / Cascade.','turn':'K2 / Turn.','mid':'K2 / Middle.','flap':'K2 / 0953.'}
objects={k:next(o for o in s.objects if o.name.startswith(st)) for k,st in names.items()}
dest=root/'Temp'
dest.mkdir(exist_ok=True)
print('PROJECT',bpy.app.version_string,s.name,s.render.fps,sha)
def read(o,dg):
 e=o.evaluated_get(dg);m=e.data;p=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',p.ravel());t=np.array(e.matrix_world);v=(p@t[:3,:3].T+t[:3,3])*1000
 f=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',f.ravel())
 a=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',a)
 return v.astype('f'),f,hashlib.sha256(a.tobytes()).hexdigest()[:12]
m.init()
shard,n=map(int,sys.argv[-2:])
o=objects['out'];mod=o.modifiers[-1];assert mod.name.startswith('实验')
fields=np.load(dest/'fit.npz')['features']
stamp='a49042451d397c69163b17d47b7404322108ee8a2443cafb876eb9e635326fb1'
def original(j):
 if not j%8:return {k:m.raw(k,j//8) for k in objects}
 with np.load(dest/'sub'/(str(j)+'.npz'))as d:
  assert str(d['sha'])==stamp
  return {k:(d[k],d[k+'_f']) for k in objects}
def lower(k,data,cut=1035):return m.patch(k,*data[k],cut)
def examine(data,other):
 v,f=lower('out',data);tr=m.tree(v,f)
 p={k:len(tr.overlap(b)) for k,b in other.items()}
 p['out_self']=m.selfhit(tr,f)
 x=lower('in',data,965);y=lower('out',data,965)
 p['vf']=round(m.points(x,y,m.tree(*x),m.tree(*y))[0],6)
 return p
t=time.perf_counter()
log=m.out/('dense'+str(shard)+'.csv')
with log.open('w',newline='')as f:
 for j in range(1368-shard,-1,-n):
  orig=original(j);v0,f0=orig['out'];s.frame_set(j//8,subframe=(j%8)/8);dg=bpy.context.evaluated_depsgraph_get()
  v,ft,_=read(o,dg);diff=np.linalg.norm(v-(v0+displace(v0,fields)),axis=1).max()
  assert diff<.002,(j,diff)
  other={k:m.tree(*pair) for k,pair in orig.items() if k!='out'}
  old=examine(orig,other)
  actual=orig.copy();actual['out']=v,ft
  dev=np.linalg.norm(v-v0,axis=1)
  new=old if np.array_equal(v,v0) and np.array_equal(ft,f0) else examine(actual,other)
  row={'t':j/8,'peak_mm':round(float(dev.max()),6),'fit_error_mm':round(float(diff),7),'vertices_over_001mm':int(sum(dev>.01))}
  for prefix,res in [('base_',old),('pose_',new)]:row.update({prefix+k:vv for k,vv in res.items()})
  if j==1368-shard:
   writer=csv.DictWriter(f,fieldnames=list(row));writer.writeheader()
  writer.writerow(row)
  if j%64<n or j>1038 and j%32<n:f.flush();print(j,round(time.perf_counter()-t,1),flush=True)
print('ENSEMBLE',shard,n,sha,time.perf_counter()-t)