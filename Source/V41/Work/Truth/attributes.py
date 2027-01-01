from pathlib import Path
import bpy,json,numpy as np,hashlib
p=Path(__file__).resolve().parent;u=p.parents[1]/'Project/Assets/Keystone/Source'
def collect(source):
 if source.endswith('blend'):
  bpy.ops.wm.open_mainfile(filepath=str(next(p.parents[2].glob('*V40-游戏运行版.blend'))),load_ui=False,use_scripts=False)
 else:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.context.scene.render.fps=24
  bpy.ops.import_scene.fbx(filepath=str(u/source),use_anim=True,anim_offset=0,use_image_search=False,ignore_leaf_bones=False,automatic_bone_orientation=False)
 s=bpy.context.scene;s.frame_set(1);ret={}
 for o in s.objects:
  if not o.name.startswith('Game_'):continue
  m=o.data
  li=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',li)
  corners=np.empty((len(li),3),'f');m.corner_normals.foreach_get('vector',corners.ravel())
  normal=corners@np.linalg.inv(np.asarray(o.matrix_world)[:3,:3]);normal/=np.maximum(1e-15,np.linalg.norm(normal,axis=1)[:,None])
  uv={}
  for l in m.uv_layers:
   a=np.empty((len(li),2),'f');l.data.foreach_get('uv',a.ravel());uv[l.name]=a
  cols={}
  for c in m.color_attributes:
   a=np.empty((len(c.data),4),'f');c.data.foreach_get('color',a.ravel())
   if c.domain=='POINT':a=a[li]
   cols[c.name]=a
  fids=[]
  for poly in m.polygons:
   key=tuple(sorted(poly.vertices))
   for i in poly.vertices:fids.append((key,i))
  pts=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',pts.ravel())
  ret[o.name]=dict(xyz=pts,uv=uv,col=cols,normal=normal,activeUV=m.uv_layers.active.name if m.uv_layers.active else '',activeColor=m.color_attributes.active_color.name if m.color_attributes.active_color else '',custom=m.has_custom_normals,ids=fids,ns=len(li),verts=len(m.vertices))
 return ret
a=collect('model.blend');R={}
for src in ('Full.fbx','Keystone.fbx'):
 b=collect(src)
 report={};err=[];uv=[];col=[]
 for nm,x in a.items():
  y=b[nm]
  if x['ids']==y['ids']:i=j=np.arange(len(x['ids']))
  else:
   # Preserve corner multiplicity for overlapping panels.
   from collections import defaultdict
   index=defaultdict(list)
   for k,key in enumerate(y['ids']):index[key].append(k)
   pairs=[(h,index[key].pop())for h,key in enumerate(x['ids'])if index[key]]
   i,j=np.asarray(pairs).T
  e=np.degrees(np.arccos(np.clip(np.sum(x['normal'][i]*y['normal'][j],axis=1),-1,1)))
  valid0=np.linalg.norm(x['normal'][i],axis=1)>.99
  valid1=np.linalg.norm(y['normal'][j],axis=1)>.99
  e=e[valid0&valid1]
  err.extend(e.tolist())
  row=dict(verts=x['verts'],sourceCorners=x['ns'],importCorners=y['ns'],checked=len(i),normalValid=len(e),zeroSource=int((~valid0).sum()),zeroReturned=int((~valid1).sum()),over1=int((e>1).sum()),normalSource=x['custom'],activeUV=[x['activeUV'],y['activeUV']],activeColor=[x['activeColor'],y['activeColor']],colRange={name:dict(min=np.round(arr.min(0),6).tolist(),max=np.round(arr.max(0),6).tolist(),unique=len(np.unique(arr,axis=0)))for name,arr in x['col'].items()},normalImport=y['custom'],deg=[float(np.mean(e)),float(np.percentile(e,95)),float(np.max(e))],sourceUV=list(x['uv']),importUV=list(y['uv']),sourceColor=list(x['col']),importColor=list(y['col']))
  def faceInfo(indices):
   vs=x['xyz'][np.asarray(indices)]*1000
   return dict(indices=list(map(int,indices)),coordinates_mm=vs.tolist(),area_mm2=float(np.linalg.norm(np.cross(vs[1]-vs[0],vs[2]-vs[0]))*.5),maxEdge_mm=float(np.linalg.norm(vs-np.roll(vs,1,axis=0),axis=1).max()))
  if x['ns']!=len(i):
   row['missingFaces']=[faceInfo(idx)for idx in sorted({x['ids'][a][0]for a in set(range(x['ns']))-set(i)})]
  if not valid1.all():row['invalidFaces']=[faceInfo(idx)for idx in sorted({y['ids'][a][0]for a in j[~valid1]})]
  for k,target in [('uv',uv),('col',col)]:
   row[k+'Diff']={}
   for name in x[k].keys()&y[k].keys():
    sx=x[k][name][i];sy=y[k][name][j];d=float(abs(sx-sy).max())
    row[k+'Diff'][name]=d;target.append(d)
  report[nm]=row
 stats=dict(meshCount=len(report),sourceCorners=sum(v['sourceCorners']for v in report.values()),checked=sum(v['checked']for v in report.values()),normalValid=len(err),zeroSource=sum(v['zeroSource']for v in report.values()),zeroReturned=sum(v['zeroReturned']for v in report.values()),over1=int((np.array(err)>1).sum()),normDegrees=[float(np.mean(err)),float(np.percentile(err,95)),float(np.max(err))],custom=[sum(x['custom']for x in dataset.values())for dataset in (a,b)],uvLayers=[sum(len(x['uv'])for x in dataset.values())for dataset in (a,b)],colorLayers=[sum(len(x['col'])for x in dataset.values())for dataset in (a,b)],uvPeak=max(uv or [None]),colorPeak=max(col or [None]))
 print(src,stats,flush=True);R[src]=dict(summary=stats,meshes=report)
(p/'Attributes.json').write_text(json.dumps(R,ensure_ascii=False,indent=1),'utf8')

