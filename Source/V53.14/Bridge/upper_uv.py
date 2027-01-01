"""Audit the evaluated B1 upper garment separately from legacy lower skirt."""
from pathlib import Path
import bpy,json,hashlib
import numpy as np
R=Path(__file__).resolve().parent
src=json.loads((R/'B1_network.json').read_text('utf8'))
p=R.parent/'Blender'/src['source']
assert hashlib.sha256(p.read_bytes()).hexdigest()==src['source_hash']
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False)
s=next(sc for sc in bpy.data.scenes if sc.get('trial')=='B1')
bpy.context.window.scene=s;s.frame_set(171)
d=next(o for o in s.objects if o.get('id524')=='Dress' and not o.hide_render)
n=int(d['skin14']);o=d.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.data;m.calc_loop_triangles()
ix=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',ix)
lin=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',lin.ravel())
orig=ix[lin]
v=np.array([o.matrix_world@q.co for q in m.vertices],dtype='d')*1000.
x=v[orig];a=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)/2
result={'source_hash':src['source_hash'],'frame':171,'upper_vertices':n,'total_vertices':len(m.vertices),'total_triangles':len(lin),'layers':{}}
for layer in m.uv_layers:
 arr=np.empty((len(m.loops),2),'f');layer.data.foreach_get('uv',arr.ravel())
 t=arr[lin].astype('d');u=t[:,1]-t[:,0];w=t[:,2]-t[:,0]
 cross=u[:,0]*w[:,1]-u[:,1]*w[:,0]
 outside=((t>1+1e-6)|(t<-1e-6)).any((1,2));degenerate=np.abs(cross)<1e-11;neg=cross<-1e-11
 records={}
 for label,mask in [('upper',orig.max(1)<n),('join',(orig.min(1)<n)&(orig.max(1)>=n)),('lower',orig.min(1)>=n)]:
  if not mask.sum():continue
  records[label]=dict(triangles=int(mask.sum()),min=t[mask].min((0,1)).round(6).tolist(),max=t[mask].max((0,1)).round(6).tolist())
  for name,sel in [('outside_01',outside),('degenerate',degenerate),('negative_signed_area',neg)]:
   records[label][name]=int((sel&mask).sum())
   records[label][name+'_share3D']=round(float(a[mask&sel].sum()/a[mask].sum()),7)
 result['layers'][layer.name]=records
print(result['layers']['Panel'])
(R/'B1_upper_UV.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')

