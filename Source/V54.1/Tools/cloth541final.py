from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(R541/'Tools'))
import cloth541,hashlib,json
out=next((R541/'Blender').glob('*.blend'))
digest=hashlib.sha256(out.read_bytes()).hexdigest()
print('official readback',digest,flush=True)
bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='B1');b16.activate(sc,171)
o=b16.ids(sc)
data={};fitted={}
for key in cloth541.KEYS:
 ob=o[key]
 chartkey=ob.data.materials[0].get('KS541_atlas',key)
 if key!='0937':
  assert ob.data.attributes.get('KS541_Grain') and ob.data.attributes.get('KS541_Direction')
  fromfile=np.load(R541/'Temp'/f'clothFlow_{chartkey}.npz')
  original=np.load(R541/'Temp'/f'clothFlow_{key}.npz')
  if key=='0940' and ob.get('KS541_chest_grain_static',False):
   fitted[key]=dict(np.load(R541/'Tools/fitWeave.npz'))
   assert np.count_nonzero((fitted[key]['orig_attribute']!=fitted[key]['attribute']).any(1))==51
  if ob.data.materials[0].get('KS541_fitted'):
   fitted[key]=dict(np.load(R541/'Tools'/f'static{key}.npz'))
  for ky,sock,field in [('KS541_Grain','vector','attribute'),('KS541_Direction','value','angle')]:
   b=np.empty_like(fromfile[field]);ob.data.attributes[ky].data.foreach_get(sock,b.ravel())
   assert np.array_equal(fromfile[field][:len(original[field])],original[field])
   if key in fitted:
    assert np.array_equal(fitted[key]['orig_'+field],fromfile[field])
    assert np.array_equal(fitted[key][field],b)
    if chartkey in ('CF0941','CF0942'):assert np.array_equal(b[len(original[field]):],fromfile[field][len(original[field]):])
   else:assert np.array_equal(b,fromfile[field])
 m=ob.data.materials[0];raw=ob.data.uv_layers['KS_Textile541']
 assert all(n.image.packed_file for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
 assert m.node_tree.animation_data.drivers[0].driver.is_valid
 a=np.array([z.uv[:]for z in raw.data])
 chartkey=m.get('KS541_atlas',key)
 atlas=np.load(R541/'Temp'/('clothUV_'+chartkey+'.npz'))
 assert np.array_equal(a,atlas['uv'])
 if chartkey in ('CF0941','CF0942'):
  pack=np.load(R541/'Temp'/f'clothCuff_{key}.npz')
  old=np.load(R541/'Temp'/f'cloth_{key}.npz')
  n=int(pack['oldcorner']);assert np.array_equal(a[:n],np.load(R541/'Temp'/f'clothUV_{key}.npz')['uv'])
  for layer,name in [('PMX_UV','uv0'),('KS_Bake16','uv')]:
   q=np.array([z.uv[:]for z in ob.data.uv_layers[layer].data])
   assert np.array_equal(q[:n],old[name]) and np.array_equal(q[n:],pack[layer])
  for name,sock,field in [('KS541_Fold','value','mask'),('KS541_FoldDye','color','color')]:
   v=np.empty((len(a),)+pack[field].shape[1:],'f')
   ob.data.attributes[name].data.foreach_get(sock,v.ravel())
   assert np.array_equal(v[n:],pack[field])
   if field=='mask':assert not np.any(v[:n])
  assert m.node_tree.nodes.get('KS541_FoldDye')
 assert int(atlas['charts'])==m['chart_count']
 assert float(atlas['ppm'])==m['reference_ppm']
 assert np.isclose(m.node_tree.nodes['物理密度 · 64 根纱线'].inputs['Scale'].default_value,float(atlas['res'])/(float(atlas['ppm'])*64*m['pitch_mm']))
 data[key]={'static_fit':key in fitted,'atlas_tag':chartkey,'uv_pixels_mm':m['reference_ppm'],'chart_count':m['chart_count'],'pitch_mm':m['pitch_mm'],'driver':[],'grain_field':key!='0937','frame_max_nonpositive':0,'frame_minimum_area':1.}
for w,d in [(640,1.8),(2186,1.8),(1024,.146)]:
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=w;sc.camera.data.ortho_scale=d
 sc.frame_set(171);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for key in cloth541.KEYS:
  m=o[key].evaluated_get(dg).data.materials[0]
  driver_read=m.node_tree.nodes['相机采样 · 像素每毫米'].outputs[0].default_value
  data[key]['driver'].append([w,d,driver_read])
 print('driver',data['Dress']['driver'][-1],flush=True)
roll=[];folds={k:[]for k in ("0941","0942")if data[k]["atlas_tag"].startswith("CF")}
if folds:
 cuffdata=np.load(R541/'Tools/cuff541.npz')
 endpoint={k:cuffdata[k+'J'] for k in folds}
 for k in folds:
  assert len(np.unique(endpoint[k]))==21
  assert len(np.unique(cuffdata[k+'I']))==26
  assert np.array_equal(np.unique(np.load(R541/'Temp'/f'clothCuff_{k}.npz')['li'])[:26],np.sort(cuffdata[k+'I']))
dyn={k:[]for k in fitted}
hood='KS_Textile541' in o['0943'].data.uv_layers
hoodframes=[]
if hood:
 arch=dict(np.load(R541/'Temp/clothUV_H0943.npz'))
 hdr=dict(np.load(R541/'Temp/clothHoodDye.npz'))
 hbase=dict(np.load(R541/'Temp/clothHoodSrc_0943.npz'))
 hcount=int(hdr['basecount'])
 hm=o['0943'].data;mat=hm.materials[-1]
 assert len(hm.loops)==hcount+30 and len(hm.polygons)==126
 assert mat['KS541_atlas']=='H0943' and mat['pitch_mm']==o['0937'].data.materials[0]['pitch_mm']
 assert mat.node_tree.animation_data.drivers[0].driver.is_valid
 assert mat.node_tree.nodes['KS541_HoodDye'].outputs['Color'].is_linked
 assert mat.node_tree.nodes['织纹切线法线'].uv_map=='KS_Textile541'
 assert 'V523_Roll'in hm.attributes
 assert all(n.image.packed_file for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
 assert np.isclose(mat.node_tree.nodes['物理密度 · 64 根纱线'].inputs['Scale'].default_value, float(arch['res'])/(float(arch['ppm'])*64*mat['pitch_mm']))
 assert all(u.use_smooth and u.material_index==1 for u in hm.polygons[-10:]) and not any(u.material_index for u in hm.polygons[:-10])
 for ky,field in [('衔接带','art'),('KS_Bake16','bake')]:
  val=np.array([u.uv[:]for u in hm.uv_layers[ky].data]);assert np.array_equal(val[:hcount],hbase[ky]) and np.array_equal(val[hcount:],hdr[field])
 mask=np.array([a.color[:]for a in hm.attributes['KS541_HoodDye'].data])
 assert np.array_equal(mask[hcount:],hdr['color']) and not mask[:hcount].any()
 def evalxyz(ob,dg):
  ev=ob.evaluated_get(dg)
  v=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',v.ravel())
  return (v.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T+np.asarray(ev.matrix_world.translation))*1000
 def hoodcheck(j,dg):
  me=o['0943'].evaluated_get(dg).data;me.calc_loop_triangles()
  face=np.empty((len(me.loop_triangles),3),'i');me.loop_triangles.foreach_get('loops',face.ravel())
  extra=face[face.min(1)>=hcount]
  assert len(extra)==10 and np.array_equal(extra-hcount,hdr['faces'])
  cs=np.empty((len(me.loops),2),'f');me.uv_layers['KS_Textile541'].data.foreach_get('uv',cs.ravel())
  assert np.array_equal(cs,arch['uv'])
  data=cs[face].astype('d')
  size=.5*np.linalg.det(data[:,1:]-data[:,0:1])
  assert size.min()>5.e-12
  t=cs[extra].astype('d')*(float(arch['res'])/float(arch['ppm']))
  vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi)
  assert np.array_equal(vi[hcount:],hdr['li'])
  p=evalxyz(o['0943'],dg)
  v=p[vi[extra]];dp=np.linalg.norm(v-np.roll(v,1,1),axis=2)
  du=np.linalg.norm(t-np.roll(t,1,1),axis=2)
  ratio=du/np.maximum(dp,1e-10)
  n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);nn=np.linalg.norm(n,axis=1)
  assert nn.min()>1.e-9
  n/=nn[:,None]
  normals=np.array([me.corner_normals[int(q)].vector[:]for q in extra.ravel()]).reshape(10,3,3)
  dot=(normals*n[:,None,:]).sum(2)
  assert np.isfinite(dot).all()
  dist=[]
  for k in ('0937','0940'):
   match=hdr['source']==int(k);c=evalxyz(o[k],dg)
   dist.extend(np.linalg.norm(c[hdr['reference'][match]]-p[hdr['li'][match]],axis=1))
  return dict(frame=j,decimated_uv_or_negative=int((size<=5.e-12).sum()),min_uv_area=size.min(),max_seam_mm=max(dist),min_normal_alignment=dot.min(),min_area_mm2=nn.min()/2,minimum=ratio.min(),maximum=ratio.max(),out_of_range_edges=int(np.count_nonzero((ratio<.5)|(ratio>2))))
fit={k:[] for k in ('0937','0940')};fittri={k:[]for k in fit};fitbasis={k:[]for k in fit}
for j in range(172):
 sc.frame_set(j);dg=bpy.context.evaluated_depsgraph_get()
 if hood:hoodframes.append(hoodcheck(j,dg))
 for k in cloth541.KEYS:
  m=o[k].evaluated_get(dg).data;m.calc_loop_triangles()
  a=np.empty((len(m.loops),2),'f');m.uv_layers['KS_Textile541'].data.foreach_get('uv',a.ravel())
  t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',t.ravel())
  pts=a[t].astype('d');x,y=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]
  size=.5*(x[:,0]*y[:,1]-x[:,1]*y[:,0])
  data[k]['frame_max_nonpositive']=max(data[k]['frame_max_nonpositive'],int(sum(size<=5e-12)))
  data[k]['frame_minimum_area']=min(data[k]['frame_minimum_area'],size.min())
  if k in fit:
   ev=o[k].evaluated_get(dg)
   vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
   co=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',co.ravel())
   fit[k].append((co.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T+np.asarray(ev.matrix_world.translation))*1000)
   fittri[k].append(t)
   if j in (171,37,130,122,160):
    # Extract evaluated corner normals, recover dP/dUV on Blender's actual loop triangles in the audit.
    normal=np.empty((len(m.loops),3),'f');m.corner_normals.foreach_get('vector',normal.ravel())
    fitbasis[k].append(normal)
  if k in fitted:
   ev=o[k].evaluated_get(dg)
   vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
   co=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',co.ravel())
   p=(co.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T*1000)[vi[t]]
   dp=np.linalg.norm(p-np.roll(p,1,1),axis=2)
   wt=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
   raw=np.empty((len(m.loops),3),'f');m.attributes['KS541_Grain'].data.foreach_get('vector',raw.ravel())
   assert np.array_equal(raw,fitted[k]['attribute'])
   check={}
   for label,field in [('before','orig_attribute'),('after','attribute')]:
    vv=fitted[k][field][t,:2].astype('d')*((2048 if k=='0940'else 1024)/data[k]['uv_pixels_mm'])
    ratio=np.linalg.norm(vv-np.roll(vv,1,1),axis=2)/np.maximum(dp,1.e-10)
    bad=((ratio<.5)|(ratio>2.)).any(1)
    check[label]=dict(area_pct=100*float(wt[bad].sum()/wt.sum()),flips=int(sum(np.linalg.det(vv[:,1:]-vv[:,0:1])<=0)),minimum=ratio.min(),maximum=ratio.max())
   dyn[k].append(check)
  if k in folds:
   nold=958 if k=='0941'else 956
   ev=o[k].evaluated_get(dg)
   vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
   co=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',co.ravel())
   p=(co.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T*1000)
   uvnew=t[t.min(1)>=nold]
   assert len(uvnew)==(len(m.loops)-nold)//3
   face=vi[uvnew];xyz=p[face]
   gf=np.empty((len(m.loops),3),'f')
   m.attributes['KS541_Grain'].data.foreach_get('vector',gf.ravel())
   q=gf[uvnew][:,:,:2].astype('d')
   dp=np.linalg.norm(xyz-np.roll(xyz,1,1),axis=2)
   du=np.linalg.norm(q-np.roll(q,1,1),axis=2)*(1024/data[k]['uv_pixels_mm'])
   ratio=du/np.maximum(dp,1.e-10)
   b=.5*np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
   i=np.argsort(ratio.ravel());w=np.cumsum(np.repeat(b,3)[i]);w/=w[-1]
   ref=o['0938'if k=='0941'else'0939'].evaluated_get(dg)
   basepts=np.empty((len(ref.data.vertices),3),'f');ref.data.vertices.foreach_get('co',basepts.ravel())
   basepts=basepts.astype('d')@np.asarray(ref.matrix_world)[:3,:3].T*1000+np.asarray(ref.matrix_world.translation)*1000
   edgepts=p[-21:]+np.asarray(ev.matrix_world.translation)*1000
   dst=np.linalg.norm(basepts[endpoint[k]]-edgepts,axis=1)
   assert np.min(dp)>1.e-8 and np.min(b)>1.e-12
   assert not np.any(np.linalg.det(q[:,1:]-q[:,0:1])<=0)
   folds[k].append(dict(frame=j,triangles=len(uvnew),grain_scale_by_area=np.interp([0,.01,.05,.5,.95,.99,1],w,ratio.ravel()[i]).round(6).tolist(),area_pct_any_edge_half_or_double=round(float(b[((ratio<.5)|(ratio>2.)).any(1)].sum()/b.sum()*100),6),seam_max_mm=float(dst.max()),nonpositive=int(sum(size[t.min(1)>=nold]<=5.e-12))))
  if k=='0937':
   ev=o[k].evaluated_get(dg)
   vi=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',vi)
   co=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',co.ravel())
   p=(co.astype('d')@np.asarray(ev.matrix_world)[:3,:3].T*1000)[vi[t]]
   dp=np.linalg.norm(p-np.roll(p,1,1),axis=2)
   du=np.linalg.norm(pts-np.roll(pts,1,1),axis=2)*(1024/data[k]['uv_pixels_mm'])
   assert np.min(dp)>1.e-9
   sv=du/dp
   b=.5*np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
   i=np.argsort(sv.ravel());w=np.cumsum(np.repeat(b,3)[i]);w/=w[-1]
   roll.append(dict(frame=j,edge_scale_by_area=np.interp([0,.01,.05,.5,.95,.99,1],w,sv.ravel()[i]).round(6).tolist(),area_pct_any_edge_half_or_double=round(float(b[((sv<.5)|(sv>2.)).any(1)].sum()/b.sum()*100),6)))
 if j%20==0:print(j,[v['frame_max_nonpositive']for v in data.values()],flush=True)
assert digest==hashlib.sha256(out.read_bytes()).hexdigest()
np.savez(R541/'Temp/clothFitFinal.npz',sha256=digest,**fit,**{k+'f':fittri[k]for k in fit},**{k+'b':fitbasis[k]for k in fit})
data['sha256']=digest
(R541/'Audit/cloth541final.json').write_text(json.dumps(data,indent=1),'utf8')
(R541/'Audit/cloth541rollframes.json').write_text(json.dumps(dict(sha256=digest,atlas=data['0937']['atlas_tag'],measurement='Per frame lapel nominal yarn space edge length / current physical edge length, area-weighted quantiles p0,1,5,50,95,99,100. Extremes are single edges. UV remains fixed as physical cloth bends.',frames=roll),indent=1),'utf8')
if folds:(R541/'Audit/cloth541cuffframes.json').write_text(json.dumps(dict(sha256=digest,measurement='Added loops only: nominal yarn millimetres / physical edge length, area weighted quantiles 0,1,5,50,95,99,100; seam uses the corresponding evaluated sleeve index for each of 21 terminal loop vertices.',folds=folds),indent=1),'utf8')
if fitted:
 check={}
 for k in fitted:
  check[k]={}
  for label in ['before','after']:
   ar=np.array([v[label]['area_pct']for v in dyn[k]])
   check[k][label]=dict(frames=int(sum(ar>0)),peak=ar.max(),peak_frame=int(ar.argmax()),mean=ar.mean(),standing=ar[171],flips=sum(v[label]['flips']for v in dyn[k]))
 (R541/'Audit/cloth541static.json').write_text(json.dumps(dict(sha256=digest,summary=check,details=dyn),indent=1),'utf8')
if hood:
 info=dict(frames=len(hoodframes),min_scale=min(v['minimum']for v in hoodframes),max_scale=max(v['maximum']for v in hoodframes),
  nonpositive=sum(v['decimated_uv_or_negative']for v in hoodframes),
  max_seam_mm=max(v['max_seam_mm']for v in hoodframes),
  min_normal_alignment=min(v['min_normal_alignment']for v in hoodframes),min_area_mm2=min(v['min_area_mm2']for v in hoodframes),
  out_of_range_edges=sum(v['out_of_range_edges']for v in hoodframes))
 print('hood',info,flush=True)
 (R541/'Audit/cloth541hood.json').write_text(json.dumps(dict(sha256=digest,summary=info,method='0943: new 10 triangles in one textile chart. Edge ratios = nominal yarn distance / current physical length. All 209 triangles tested for UV orientation only. Normal alignment is measured on the 10 new triangles. Seam distances compare all 12 attachment vertices with 0937 and 0940.',frames=hoodframes),indent=1),'utf8')
